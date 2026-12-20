#pragma once
#if defined(TRACKER_HW_V4_R2)
#include <NetworkClient.h>
#include <microlink.h>
namespace tailnet {
bool enabled();
void probe();
bool ready(); // Called only by uploader worker, bounded wait and WDT servicing.
const char* url();
class Client final : public NetworkClient {
public:
    ~Client() override { stop(); }
    Client() = default;
    Client(const Client&) = delete;
    Client& operator=(const Client&) = delete;
    int connect(IPAddress ip,uint16_t port) override;
    int connect(IPAddress ip,uint16_t port,int32_t timeout) override;
    int connect(const char* host,uint16_t port) override;
    int connect(const char* host,uint16_t port,int32_t timeout) override;
    size_t write(uint8_t b) override {return write(&b,1);}
    size_t write(const uint8_t* data,size_t size) override;
    int available() override;
    int peek() override;
    int read() override;
    int read(uint8_t* data,size_t size) override;
    size_t readBytes(char* data,size_t size) override;
    size_t readBytes(uint8_t* data,size_t size) override {return readBytes((char*)data,size);}
    uint8_t connected() override;
    void stop() override;
    void flush() override {} // send() completes its writes; never discard received bytes.
    void setConnectionTimeout(uint32_t ms) override {connectTimeout_=ms;}
private:
    microlink_tcp_socket_t* socket_{};
    uint8_t buffer_[1024];
    size_t at_{},len_{};
    uint32_t connectTimeout_=10000;
};
}
#endif
