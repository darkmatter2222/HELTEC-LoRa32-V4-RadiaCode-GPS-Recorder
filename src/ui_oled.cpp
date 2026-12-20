#if defined(TRACKER_HW_V4_R2)
#include "ui.h"
#include "config.h"
#include "gps_module.h"
#include "session_store.h"
#include "wifi_uploader.h"
#include "button_logic.h"
#include "oled_frame.h"
#include <Adafruit_GFX.h>
#include <Adafruit_SSD1306.h>
#include <Wire.h>
#include <algorithm>
#include <cmath>

namespace {
struct Image : oled::Frame {
    uint32_t event{}, when{}, composed{}, started{};
    int screen{}, type{};
};
Image pool[3];
QueueHandle_t freeImages{}, readyImages{};
Adafruit_SSD1306 panel(128,64,&Wire,cfg::OLED_RESET);
bool running = false;
portMUX_TYPE lock = portMUX_INITIALIZER_UNLOCKED;
Ui::Metrics metrics{};
class Surface : public Adafruit_GFX {
public:
    Surface() : Adafruit_GFX(128,64) {}
    Image* image{};
    void drawPixel(int16_t x,int16_t y,uint16_t color) override { image->pixel(x,y,color!=0); }
} canvas;
void label(int x,int y,const char* text,int size=1,bool inverse=false) {
    canvas.setTextColor(inverse?0:1);
    canvas.setTextSize(size);
    canvas.setCursor(x,y);
    canvas.print(text);
}
void line(int y,const char* text,int size=1) { label(0,y,text,size); }

constexpr const char* rateUnit="\xE6Sv/h"; // CP437 micro sign
// Render the classic 5x7 font at intermediate sizes without heap allocation.
struct Digit : Adafruit_GFX {
    uint8_t rows[7]{};
    Digit() : Adafruit_GFX(6,8) {}
    void drawPixel(int16_t x,int16_t y,uint16_t color) override {
        if(color && x>=0 && x<5 && y>=0 && y<7) rows[y]|=1u<<x;
    }
};
void number(int y,double value,int decimals,const char* unit,bool valid,bool compactLeft=false) {
    char digits[48]="---";
    if(valid && std::isfinite(value) && value>=0) {
        snprintf(digits,sizeof(digits),"%.*f",decimals,value);
        if(strlen(digits)>8) snprintf(digits,sizeof(digits),"%.1e",value);
    }
    const int count=strlen(digits);
    // CPS occupies x=0..46. Keep all five glyph columns even at eight characters.
    const int pitch=compactLeft?std::min(13,48/count):std::min(16,80/count);
    const int width=compactLeft?std::max(5,pitch-2):pitch-3;
    for(int i=0;i<count;++i) {
        Digit glyph;
        glyph.drawChar(0,0,digits[i],1,0,1);
        const int left=compactLeft?i*pitch:85-(count-i)*pitch;
        for(int row=0;row<18;++row) {
            const auto bits=glyph.rows[(row*7+3)/18];
            for(int col=0;col<width;++col)
                if(bits & (1u<<((col*5+2)/width)))
                    canvas.drawPixel(left+col,y+1+row,1);
        }
    }
    label(compactLeft?49:94,y+6,unit);
}
void header(const char* detector,bool fix,unsigned sats,int battery,bool recording) {
    char text[16];
    canvas.fillRect(0,0,128,11,1);
    label(2,2,detector,1,true);
    if(fix) snprintf(text,sizeof(text),"GPS %u",sats);
    else snprintf(text,sizeof(text),"NO FIX");
    label(36,2,text,1,true);
    if(recording) canvas.fillCircle(82,5,3,0);
    if(battery>=0) {
        snprintf(text,sizeof(text),"%d%%",battery);
        label(113-6*strlen(text),2,text,1,true);
    }
    canvas.drawRect(115,2,11,7,0);
    canvas.fillRect(126,4,2,3,0);
    if(battery>0) canvas.fillRect(117,4,(7*battery+99)/100,3,0);
}
void counter(int y,const char* name,bool known,uint32_t value) {
    // Three label cells and six right-aligned value cells, including overflow.
    char text[7]="--";
    if(known) {
        if(value>999999) snprintf(text,sizeof(text),"%luM+",(unsigned long)(value/1000000));
        else snprintf(text,sizeof(text),"%lu",(unsigned long)value);
    }
    label(73,y,name);
    label(127-6*strlen(text),y,text);
}
void dashboard(bool fresh,float rate,float cps,bool queueKnown,uint32_t queued,
               bool samplesKnown,uint32_t samples) {
    number(14,rate,3,rateUnit,fresh);
    canvas.drawFastHLine(0,38,128,1);
    number(42,cps,1,"CPS",fresh,true);
    canvas.drawFastVLine(69,41,21,1);
    counter(42,"Up",queueKnown,queued);
    counter(54,"Smp",samplesKnown,samples);
}
void displayTask(void*) {
    Image* image;
    for (;;) {
        if (xQueueReceive(readyImages,&image,portMAX_DELAY)!=pdTRUE) continue;
        uint32_t start=micros();
        memcpy(panel.getBuffer(),image->bytes,sizeof(image->bytes));
        panel.display();
        uint32_t end=micros();
        if (image->event) {
            portENTER_CRITICAL(&lock);
            metrics.painted=image->event; metrics.screen=image->screen;
            metrics.ms=millis()-image->when;
            metrics.worst=std::max(metrics.worst,metrics.ms);
            metrics.compose=image->composed-image->started;
            metrics.wait=start-image->composed;
            metrics.transfer=end-start; metrics.pixels=128*64;
            portEXIT_CRITICAL(&lock);
        }
        xQueueSend(freeImages,&image,portMAX_DELAY);
    }
}
}
void Ui::begin() {
    Wire.begin(cfg::OLED_SDA,cfg::OLED_SCL);
    Wire.setTimeOut(25);
    if (!panel.begin(SSD1306_SWITCHCAPVCC,0x3c,true,false)) {
        Serial.println("[UI] OLED allocation failed"); return;
    }
    canvas.setTextColor(1); canvas.setTextWrap(false); canvas.cp437(true);
    freeImages=xQueueCreate(3,sizeof(Image*)); readyImages=xQueueCreate(3,sizeof(Image*));
    if (!freeImages || !readyImages) return;
    for (auto& image:pool) { Image* ptr=&image; xQueueSend(freeImages,&ptr,0); }
    running=xTaskCreatePinnedToCore(displayTask,"oled",4096,nullptr,2,nullptr,0)==pdPASS;
}
Ui::Metrics Ui::metrics() const {
    portENTER_CRITICAL(&lock); auto copy=::metrics; portEXIT_CRITICAL(&lock); return copy;
}
bool Ui::asynchronous() const { return running; }
bool Ui::canAccept() const { return running && uxQueueMessagesWaiting(freeImages); }
void Ui::setSources(GpsModule* g,SessionStore* s,RadiaCode* r) { gps_=g;store_=s;rc_=r; }
void Ui::setReading(const RadiaCode::Reading& r) { lastReading_=r; }
void Ui::setRadiaState(RadiaCode::State s,const String& a) { rcState_=s;rcAddr_=a;if(s!=RadiaCode::State::Ready)lastReading_.valid=false; }
void Ui::enterPicker(const std::vector<RadiaCode::ScanResult>& results) {
    pickList_=results; pickerOrder_.clear();
    for (int i=0;i<int(results.size());++i) pickerOrder_.push_back(i);
    std::stable_sort(pickerOrder_.begin(),pickerOrder_.end(),[&](int a,int b){
        if (results[a].likelyMatch!=results[b].likelyMatch) return results[a].likelyMatch;
        return results[a].rssi>results[b].rssi;
    });
    if(screen_!=SCREEN_PICKER)pickerCursor_=0;
    pickerCursor_=std::min(pickerCursor_,int(results.size()));screen_=SCREEN_PICKER;
}
void Ui::onShortPress() {
    if(screen_==SCREEN_PICKER)pickerCursor_=blogic::nextPickerCursor(pickerCursor_,pickList_.size());
    else screen_=Screen(blogic::nextScreen(screen_,SCREEN_NORMAL_COUNT));
}
void Ui::onLongPress() {
    switch(screen_) {
    case SCREEN_STATS:pendingAction_=ACTION_START_PICKER;break;
    case SCREEN_GPS:onShortPress();break;
    case SCREEN_STORAGE:pendingAction_=ACTION_FORCE_SYNC;break;
    case SCREEN_DOSE:pendingAction_=ACTION_RESET_DOSE;break;
    case SCREEN_PICKER:
        if(blogic::pickerCancelSlot(pickerCursor_,pickList_.size()))pendingAction_=ACTION_CANCEL_PICKER;
        else {
            auto& p=pickList_[pickerOrder_[pickerCursor_]];
            pickedAddr_=p.address.c_str();pickedAddrType_=p.addrType;pendingAction_=ACTION_PICK_DEVICE;
        } break;
    default:break;
    }
}
void Ui::tick(uint32_t event,uint32_t when,int type) {
    if(!running)return;
    Image* next;
    if(xQueueReceive(freeImages,&next,0)!=pdTRUE)return;
    next->clear();next->started=micros();next->event=event;next->when=when;next->screen=screen_;next->type=type;
    canvas.image=next;
    char b[64];
    const bool fix=gps_ && gps_->hasFix();
    const unsigned sats=gps_?gps_->satellites():0;
    const bool fresh=lastReading_.valid && millis()-lastReading_.timestampMs<5000;
    const char* detector="OFF";
    switch(rcState_) {
    case RadiaCode::State::Scanning: detector="SCAN";break;
    case RadiaCode::State::Connecting: detector="LINK";break;
    case RadiaCode::State::Initializing: detector="INIT";break;
    case RadiaCode::State::Ready: detector=fresh?"RC OK":"WAIT";break;
    default:break;
    }
    header(detector,fix,sats,vbatPct_,fix && fresh && store_ && store_->isRecording());
    if(screen_==SCREEN_STATS) {
        dashboard(fresh,lastReading_.uSvPerHour,lastReading_.cps,
                  wifi_ && wifi_->known(),wifi_?wifi_->queued():0,
                  store_!=nullptr,store_?store_->sampleCount():0);
    } else if(screen_==SCREEN_GPS) {
        if(fix) {
            snprintf(b,sizeof(b),"Lat %+.6f",gps_->latitude());line(14,b);
            snprintf(b,sizeof(b),"Lon %+.6f",gps_->longitude());line(24,b);
            snprintf(b,sizeof(b),"%.0f m   %.1f km/h",gps_->altitudeMeters(),gps_->speedKph());line(35,b);
            if(gps_->accuracyMeters()>=0)
                snprintf(b,sizeof(b),"HDOP %.1f  +/-%0.0fm",gps_->hdop(),gps_->accuracyMeters());
            else snprintf(b,sizeof(b),"HDOP --   +/- --");
            line(46,b);
            snprintf(b,sizeof(b),"Satellites %u",sats);line(56,b);
        } else {
            line(15,"GPS SEARCH",2);
            snprintf(b,sizeof(b),"%u satellites",sats);line(34,b);
            if(fresh) snprintf(b,sizeof(b),"%.3f %s",lastReading_.uSvPerHour,rateUnit);
            else snprintf(b,sizeof(b),"Waiting for detector");
            line(45,b);
            if(fresh) { snprintf(b,sizeof(b),"%.1f CPS",lastReading_.cps);line(56,b); }
        }
    } else if(screen_==SCREEN_STORAGE) {
        unsigned used=store_?store_->cachedUsage()/1024:0;
        unsigned total=store_?store_->totalBytes()/1024:0;
        snprintf(b,sizeof(b),"Disk %u/%u KiB",used,total);line(14,b);
        size_t bytes=wifi_ && wifi_->busy()?wifi_->fileBytes():0;
        float fraction=bytes?float(wifi_->ackBytes())/bytes:(total?float(used)/total:0);
        canvas.drawRect(0,24,128,6,1);
        canvas.fillRect(2,26,int(124*std::min(1.f,fraction)),2,1);
        snprintf(b,sizeof(b),"Queue %u  Sent %lu",unsigned(wifi_?wifi_->queued():0),(unsigned long)(wifi_?wifi_->uploadedCount():0));line(33,b);
        if(bytes) snprintf(b,sizeof(b),"Upload %.0f%%",100*fraction);
        else snprintf(b,sizeof(b),"%.21s",wifi_?wifi_->result():"Offline");
        line(44,b);line(56,"Hold: sync now");
    } else if(screen_==SCREEN_DOSE) {
        number(15,tripDoseMicroSv_,3,"\xE6Sv",true);
        canvas.drawFastHLine(0,39,128,1);
        if(fresh) snprintf(b,sizeof(b),"Rate %.3f %s",lastReading_.uSvPerHour,rateUnit);
        else snprintf(b,sizeof(b),"Rate --- %s",rateUnit);
        line(43,b);line(56,"Hold: reset dose");
    } else {
        int first=blogic::pickerStart(pickerCursor_,4);
        for(int row=0;row<4 && first+row<=int(pickList_.size());++row) {
            int index=first+row;
            const char* name=index==int(pickList_.size())?"Cancel":pickList_[pickerOrder_[index]].name.c_str();
            if(!*name && index<int(pickList_.size()))name=pickList_[pickerOrder_[index]].address.c_str();
            snprintf(b,sizeof(b),"%c %.19s",index==pickerCursor_?'>':' ',name);bool selected=index==pickerCursor_;
            if(selected) canvas.fillRect(0,12+row*11,128,11,1);
            label(1,14+row*11,b,1,selected);
        }
        line(57,"Tap: next  Hold: pick");
    }
    next->composed=micros();xQueueSend(readyImages,&next,portMAX_DELAY);
}
#endif
