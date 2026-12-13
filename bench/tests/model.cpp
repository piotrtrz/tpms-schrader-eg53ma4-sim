#include "../src/output.h"
#include <cassert>
#include <cstring>

int main() {
  settings_t profile;
  settings_defaults(&profile);
  settings_generate_ids(&profile, 1);
  Studio s;
  Output out;
  int sends=0;
  auto send=[&](const uint8_t *frame) {
    uint8_t expected[TPMS_TX_BYTES];
    const unsigned i=s.mode==Mode::Periodic ? (sends/3)%WHEEL_COUNT : s.step-1;
    assert(i<WHEEL_COUNT);
    assert(tpms_build_frame(expected, profile.wheels[i].id, (220+i)*10, 23, profile.flags));
    assert(!memcmp(frame,expected,sizeof(expected)));
    ++sends;
    return true;
  };
  auto service=[&](uint32_t t) {
    s.tick(t,out.remaining!=0);
    out.service(s,profile,t,send);
  };
  static_assert(WHEEL_COUNT == 4);
  // A legacy NVS blob with a one-wheel selection still has four pressures.
  const uint16_t legacy[]={1,220,221,222,223};
  static_assert(sizeof(legacy)==sizeof(s.config));
  std::memcpy(static_cast<void*>(&s.config),legacy,sizeof(legacy));
  for (int i=0;i<4;i++) assert(s.config.values[i]==220+i);
  constexpr int n=WHEEL_COUNT;
  assert(s.config.valid());
  sends=0;
  assert(s.start(Mode::Learn,0));
  for (int i=1;i<=n;++i) {
    unsigned start=(i-1)*3000;
    assert(s.running() && s.step==unsigned(i));
    for(unsigned t=0;t<=1990;t+=10) service(start+t);
    assert(!out.remaining && sends==6*i-3);
    for(unsigned t=2000;t<=2100;t+=10) service(start+t);
    assert(sends==6*i);
    assert(s.next(start+3000));
  }
  const unsigned end=n*3000;
  assert(s.mode==Mode::Periodic && s.step==0 && !s.next(end));
  service(end);
  service(end+29999);
  assert(sends==6*n && s.secondsLeft(end+29999,30000)==1);
  sends=0;
  for(int j=1;j<=2;++j) {
    for(int t=0;t<=29950;t+=50) service(end+j*30000+t);
    assert(sends==3*n*j && !out.remaining);
  }
  s.stop();
  service(end+95000);
  assert(sends==6*n);
  sends=0;
  assert(s.start(Mode::Sweep,0));
  assert(!s.next(1) && !s.start(Mode::Learn,2));
  for(int t=0;t<n*6000;t+=10) {
    service(t);
    assert(s.mode==Mode::Sweep && s.step==unsigned(t/6000+1));
  }
  service(n*6000);
  assert(s.mode==Mode::Done && sends==n*3);
  assert(s.start(Mode::Learn,0));
  service(0);
  s.stop();
  service(200);
  assert(sends==n*3+1);

  s.start(Mode::Learn,UINT32_MAX-100);
  s.tick(59898); assert(s.mode==Mode::Learn);
  s.tick(59899); assert(s.mode==Mode::Timeout);
  s.start(Mode::Learn,0);
  for(unsigned i=1;i<4;i++) assert(s.next(15000*i));
  assert(s.secondsLeft(59000,30000)==1);
  assert(!s.next(60000) && s.mode==Mode::Timeout);
  s.start(Mode::Learn,0);
  out.service(s,profile,0,[](const uint8_t*){return false;});
  assert(s.mode==Mode::Fault);

  Controls keys{{1}};
  int toggles=0;
  s.stop();
  sends=0;
  auto sample=[&](bool down, uint32_t t){
    s.tick(t,out.remaining!=0);
    toggles+=keys.update(s,down,t);
    out.service(s,profile,t,send);
  };
  auto edge=[&](bool down, uint32_t t){
    sample(down,t);sample(down,t+35);
  };
  auto click=[&](uint32_t t){edge(true,t);edge(false,t+100);};
  edge(true,0);sample(true,6000);edge(false,7000);
  assert(!s.running());
  click(8000);
  edge(true,9000);edge(false,13999);
  assert(!s.running() && sends==0 && !toggles);
  // Four taps, then one outside the 5 s window. Next four finish a new gesture.
  for(int i=0;i<4;i++)click(15000+i*300);
  click(20000);
  assert(!toggles);
  for(int i=1;i<=4;i++) click(20000+i*300);
  assert(toggles==1 && sends==0);
  for(int i=0;i<5;i++) click(22000+i*300);
  assert(toggles==2 && !s.running() && sends==0);

  edge(true,25000);sample(true,29999);assert(!s.running());
  sample(true,30000);
  assert(s.mode==Mode::Learn && s.step==1 && sends==1);
  sample(true,30050);sample(true,30100);edge(false,30200);
  assert(s.step==1 && sends==3);
  for(unsigned i=1;i<=3;i++) {
    unsigned t=30500+i*500;
    click(t);
    sample(false,t+185);sample(false,t+235);
    assert(s.mode==Mode::Learn && s.step==i+1);
  }
  assert(sends==12);
  click(33000);
  assert(s.mode==Mode::Periodic && sends==12);
  for(int i=0;i<5;i++) click(34000+i*300);
  assert(s.mode==Mode::Periodic && toggles==3 && sends==12);
  sample(false,63134); assert(sends==12);
  sample(false,63135); assert(sends==13);
  edge(true,64000);sample(true,65500);edge(false,70000);
  assert(!s.running() && toggles==3);

  s.start(Mode::Learn,71000);
  edge(true,71500);sample(true,73000);edge(false,77000);
  assert(!s.running() && toggles==3);
  s.start(Mode::Learn,78000);
  edge(true,137900);edge(false,138200);
  assert(s.mode==Mode::Timeout && toggles==3);
  assert(s.start(Mode::Sweep,140000));
  edge(true,145000);sample(true,146000);edge(false,146600);
  assert(!s.running() && toggles==3);

  Indicator indicator;
  assert(indicator.level(s,s.last));
  for(unsigned count=2;count<=3;++count){
    indicator.setting=indicator.toggled();
    indicator.confirm(40000);
    bool prev=false;
    unsigned rises=0;
    for(unsigned t=0;t<1000;t+=10){
      bool on=indicator.level(s,40000+t);
      if(on && !prev)++rises;
      prev=on;
    }
    assert(rises==count);
    assert(indicator.enabled(42000)==(count==3));
  }
  Indicator boot;
  boot.setting=Indicator::Startup;
  s.stop(Mode::Fault);
  assert(boot.level(s,29999) && !boot.level(s,30000));
  assert(!boot.level(s,UINT32_MAX) && !boot.level(s,0));
  indicator.setting=Indicator::Off;
  assert(!indicator.level(s,42000));
  assert(indicator.toggled()==Indicator::Normal);
  s.config.values[3]=501; assert(!s.config.valid());
  Button b{1};
  assert(!b.changed(true, 0));
  assert(!b.changed(false, 3));
  assert(!b.changed(true, UINT32_MAX-20));
  assert(b.changed(true, 15));
  assert(!b.changed(true, 900));
}
