#if defined(TRACKER_HW_V4_R2)
#include "tailnet.h"
#include "tailnet_policy.h"
#include "secrets.h"
#include <WiFi.h>
#include <esp_task_wdt.h>
#include <algorithm>
#ifndef TRACKER_TAILNET_ENABLED
#define TRACKER_TAILNET_ENABLED 0
#define TRACKER_TAILNET_AUTH_KEY ""
#define TRACKER_TAILNET_PEER ""
#define TRACKER_TAILNET_PORT 8000
#define TRACKER_TAILNET_PATH "/ingest/csv"
#endif
namespace tailnet {
namespace {
microlink_t* link{};
bool started{};
String previousNetwork;
uint32_t allowedPeer{};
String endpoint;
}
bool enabled(){return TRACKER_TAILNET_ENABLED!=0;}
void probe(){
    const int count=microlink_get_peer_count(link);
    Serial.printf("[PROBE] peers=%d\n",count);
    for(int i=0;i<count;++i){
        microlink_peer_info_t peer{};
        if(microlink_get_peer_info(link,i,&peer)!=ESP_OK || peer.vpn_ip!=allowedPeer) continue;
        Serial.printf("[PROBE] target present online=%d direct=%d\n",peer.online,peer.direct_path);
        Client client;
        bool ok=client.connect(TRACKER_TAILNET_PEER,TRACKER_TAILNET_PORT,5000);
        if(ok){
            client.printf("GET /health HTTP/1.1\r\nHost: %s:%u\r\nConnection: close\r\n\r\n",
                          TRACKER_TAILNET_PEER,unsigned(TRACKER_TAILNET_PORT));
            uint32_t start=millis();
            char status[32]{};
            size_t used=0;
            while(used<sizeof(status)-1 && millis()-start<5000){
                int c=client.read();
                if(c<0){vTaskDelay(1);continue;}
                if(c=='\r' || c=='\n')break;
                status[used++]=char(c);
            }
            int code=0;
            sscanf(status,"HTTP/%*d.%*d %d",&code);
            Serial.printf("[PROBE] health HTTP %d\n",code);
        }
        client.stop();
        Serial.println(ok ? "[PROBE] TCP connected" : "[PROBE] TCP failed");
        return;
    }
    Serial.println("[PROBE] target missing");
}
const char* url(){
    if(endpoint.isEmpty()) endpoint=String("http://")+TRACKER_TAILNET_PEER+":"+String(TRACKER_TAILNET_PORT)+TRACKER_TAILNET_PATH;
    return endpoint.c_str();
}
bool ready(){
    if(!enabled() || WiFi.status()!=WL_CONNECTED || !tailnet_policy::peer(TRACKER_TAILNET_PEER,allowedPeer))return false;
    if(!link){
        microlink_config_t c{};
        c.auth_key=TRACKER_TAILNET_AUTH_KEY;c.device_name="heltec-v4-radiacode";
        c.enable_derp=true;c.enable_stun=true;c.enable_disco=true;c.max_peers=8;
        c.wifi_tx_power_dbm=8;c.priority_peer_ip=allowedPeer;
        link=microlink_init(&c);
        if(!link){Serial.println("[TAILNET] init failed; queued files retained");return false;}
    }
    String network=WiFi.BSSIDstr()+"/"+WiFi.localIP().toString();
    if(!started){
        if(microlink_start(link)!=ESP_OK)return false;
        started=true;previousNetwork=network;
    }else if(network!=previousNetwork){
        if(microlink_rebind(link)!=ESP_OK)return false;
        previousNetwork=network;
    }
    uint32_t start=millis();
    while(!microlink_is_connected(link) && millis()-start<20000){
        esp_task_wdt_reset();vTaskDelay(pdMS_TO_TICKS(100));
        if(WiFi.status()!=WL_CONNECTED)return false;
    }
    return microlink_is_connected(link);
}
int Client::connect(IPAddress ip,uint16_t port){return connect(ip,port,connectTimeout_);}
int Client::connect(IPAddress ip,uint16_t port,int32_t timeout){return connect(ip.toString().c_str(),port,timeout);}
int Client::connect(const char* host,uint16_t port){return connect(host,port,connectTimeout_);}
int Client::connect(const char* host,uint16_t port,int32_t timeout){
    stop();uint32_t ip{};
    if(!link || !started || !tailnet_policy::peer(host,ip) || ip!=allowedPeer || port!=TRACKER_TAILNET_PORT)return 0;
    esp_task_wdt_reset();
    uint32_t budget=std::min<uint32_t>(5000,timeout>0?uint32_t(timeout):connectTimeout_);
    socket_=microlink_tcp_connect(link,ip,port,budget);
    esp_task_wdt_reset();
    return socket_!=nullptr;
}
size_t Client::write(const uint8_t* data,size_t size){
    if(!socket_ || !size)return 0;
    size_t sent=0;
    while(sent<size){
        esp_task_wdt_reset();
        size_t chunk=std::min<size_t>(1024,size-sent);
        if(microlink_tcp_send(socket_,data+sent,chunk)!=ESP_OK){setWriteError();stop();return sent;}
        sent+=chunk;
    }
    esp_task_wdt_reset();return sent;
}
int Client::available(){
    if(at_<len_)return int(len_-at_);
    at_=len_=0;
    if(!socket_)return 0;
    // Zero selects the library's potentially long socket timeout; use a short poll.
    int n=microlink_tcp_recv(socket_,buffer_,sizeof(buffer_),1);
    if(n>0)len_=n;
    return int(len_);
}
int Client::peek(){return available()?buffer_[at_]:-1;}
int Client::read(){return available()?buffer_[at_++]:-1;}
int Client::read(uint8_t* data,size_t size){
    if(!size)return 0;
    size_t n=std::min(size,size_t(available()));
    if(!n)return -1;
    memcpy(data,buffer_+at_,n);at_+=n;return int(n);
}
size_t Client::readBytes(char* data,size_t size){
    size_t done=0;uint32_t last=millis();
    while(done<size && millis()-last<getTimeout()){
        int n=read((uint8_t*)data+done,size-done);
        if(n>0){done+=n;last=millis();}
        else if(!connected())break;
        else {esp_task_wdt_reset();vTaskDelay(1);}
    }
    return done;
}
uint8_t Client::connected(){return at_<len_ || (socket_ && microlink_tcp_is_connected(socket_));}
void Client::stop(){if(socket_)microlink_tcp_close(socket_);socket_=nullptr;at_=len_=0;}
}
#endif
