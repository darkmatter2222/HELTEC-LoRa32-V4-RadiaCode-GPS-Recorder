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
void line(int y,const char* text,int size=1) {
    canvas.setTextSize(size); canvas.setCursor(0,y); canvas.print(text);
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
    canvas.setTextColor(1); canvas.setTextWrap(false);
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
    const char* names[]={"STATS","GPS","STORAGE","DOSE","DEVICES"};
    snprintf(b,sizeof(b),"%s  BAT %d%%",names[screen_],vbatPct_);line(0,b);
    canvas.drawFastHLine(0,9,128,1);
    bool fresh=lastReading_.valid && millis()-lastReading_.timestampMs<5000;
    if(screen_==SCREEN_STATS) {
        if(fresh)snprintf(b,sizeof(b),"%.3f uSv/h",lastReading_.uSvPerHour);else snprintf(b,sizeof(b),"Waiting for detector");line(14,b);
        snprintf(b,sizeof(b),"CPS %.1f  BLE %s",fresh?lastReading_.cps:0,rcState_==RadiaCode::State::Ready?"OK":"WAIT");line(26,b);
        snprintf(b,sizeof(b),"GPS %s  SAT %u",gps_&&gps_->hasFix()?"FIX":"WAIT",gps_?gps_->satellites():0);line(38,b);
        snprintf(b,sizeof(b),"REC %lu",(unsigned long)(store_?store_->lifetimeSamples():0));line(50,b);
    } else if(screen_==SCREEN_GPS) {
        snprintf(b,sizeof(b),"%s  SAT %u",gps_&&gps_->hasFix()?"FIX":"NO FIX",gps_?gps_->satellites():0);line(14,b);
        if(gps_&&gps_->hasFix()) {
            snprintf(b,sizeof(b),"Lat %.6f",gps_->latitude());line(26,b);
            snprintf(b,sizeof(b),"Lon %.6f",gps_->longitude());line(38,b);
            snprintf(b,sizeof(b),"%.1f km/h HDOP %.1f",gps_->speedKph(),gps_->hdop());line(50,b);
        }
    } else if(screen_==SCREEN_STORAGE) {
        snprintf(b,sizeof(b),"Used %u / %u KiB",unsigned(store_?store_->cachedUsage()/1024:0),unsigned(store_?store_->totalBytes()/1024:0));line(14,b);
        snprintf(b,sizeof(b),"Queue %u  Sent %lu",unsigned(wifi_?wifi_->queued():0),(unsigned long)(wifi_?wifi_->uploadedCount():0));line(26,b);
        snprintf(b,sizeof(b),"%s",wifi_?wifi_->result():"Offline");line(38,b);
        line(50,"Hold: request sync");
    } else if(screen_==SCREEN_DOSE) {
        snprintf(b,sizeof(b),"%.3f",tripDoseMicroSv_);line(16,b,2);line(37,"Cumulative uSv");line(50,"Hold: reset dose");
    } else {
        int first=blogic::pickerStart(pickerCursor_,4);
        for(int row=0;row<4 && first+row<=int(pickList_.size());++row) {
            int index=first+row;
            const char* name=index==int(pickList_.size())?"Cancel":pickList_[pickerOrder_[index]].name.c_str();
            if(!*name && index<int(pickList_.size()))name=pickList_[pickerOrder_[index]].address.c_str();
            snprintf(b,sizeof(b),"%c %.19s",index==pickerCursor_?'>':' ',name);line(14+row*12,b);
        }
    }
    next->composed=micros();xQueueSend(readyImages,&next,portMAX_DELAY);
}
#endif
