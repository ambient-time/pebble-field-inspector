"""Host checks of the watch's actual day-window helper and message contract."""
import json
import os
from pathlib import Path
import subprocess
import tempfile

root = Path(__file__).resolve().parents[1]
source = (root / 'src/c/main.c').read_text()
start = source.index('static time_t day_start(')
end = source.index('\nstatic void next_snapshot(', start)
helper = source[start:end]
program = '''#include <time.h>
#include <assert.h>
#include <stdio.h>
static time_t s_collected_at;
''' + helper + '''
int main(void) {
  struct tm local={0}; local.tm_year=126;local.tm_mon=2;local.tm_mday=9;local.tm_hour=12;local.tm_isdst=-1;
  s_collected_at=mktime(&local);
  assert(day_start(0)-day_start(1)==23*3600);
  for(int i=0;i<8;i++){struct tm d=*localtime(&(time_t){day_start(i)});assert(d.tm_hour==0);assert(d.tm_mday==9-i);}
  local.tm_mon=10;local.tm_mday=2;local.tm_isdst=-1;s_collected_at=mktime(&local);
  assert(day_start(0)-day_start(1)==25*3600);
  puts("PASS today plus seven complete local days across DST");
}
'''
with tempfile.TemporaryDirectory() as tmp:
    c = Path(tmp) / 'day.c'; c.write_text(program)
    binary = Path(tmp) / 'day'
    subprocess.run(['cc', '-std=c99', '-Wall', '-Werror', str(c), '-o', str(binary)], check=True)
    subprocess.run([str(binary)], env={**os.environ, 'TZ': 'America/Los_Angeles'}, check=True)
assert 'stage>=1 && stage<=16' in source
assert 'int ago=(stage-1)/2' in source
assert 'health_service_activities_iterate(HealthActivitySleep' in source
assert 'end-start>=7200' in source
keys = json.loads((root / 'package.json').read_text())['pebble']['messageKeys']
assert keys[:17] == ['RequestType','RequestId','Prompt','SpeakerAvailable','Muted','ResponseText','StatusText','AudioExpected','AudioBegin','AudioChunk','AudioEnd','AudioAck','AudioSequence','Demo','Configured','VoiceEnabled','Volume']
assert not any(x in source for x in ['speaker_', 'FiAudio'])
assert 's_home_page.count?"Select: open":"Choose on phone"' in source
assert 's_home_page.count?"Up/Down: choose":"Back: home"' in source
print('PASS preserved message IDs, text-only build, and sleep episode contract')

# Compile the real button handlers against narrow platform stubs: home shortcuts
# must not become collection/provider actions while reading a saved record.
handlers = source[source.index('static void local_action('):source.index('static void clicks(', source.index('static void local_action('))]
request_helper = source[source.index('static void request('):source.index('static void retry_flush(')]
confirm_sent = source[source.index('static bool home_confirm_sent(void)'):source.index('\nstatic void home_cancel(void) {')]
program = r'''#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include "signal_home.h"
#include "signal_transport.h"
typedef void *ClickRecognizerRef;
enum { VIEW_MENU, VIEW_READER, VIEW_HELP, VIEW_WAIT, VIEW_DICTATION, VIEW_HISTORY, VIEW_REVIEW, VIEW_HOME_LIST, VIEW_HOME_DETAIL, VIEW_HOME_REVIEW, VIEW_HOME_RESULT, VIEW_HOME_HANDOFF, VIEW_QUESTION_DRAFT, VIEW_QUESTION_SYSTEMS, VIEW_QUESTION_REVIEW, VIEW_QUESTION_PHONE };
static int s_view, s_scroll, s_scroll_max=200, requests, asks, cancels, exits;
static bool s_connected, s_bridge_ready, s_ready_pending, s_phone_record;
static char s_status[160], s_kind[24], s_prompt[401], s_answer[1024], s_phone_hint[100];
static SignalTransport s_transport;
static SignalHomePage s_question_systems;
static int s_question_row,question_requests;
static unsigned s_question_page,s_question_expires,s_cancel_id;
static bool s_question_read,s_question_selected,s_question_has_prompt;
static char s_question_draft[65],s_question_review[65],s_question_mode[8],s_question_system[65],s_record_id[65],s_context_id[65],s_record_kind[8],s_context_kind[8];
static void question_request(const char *kind){question_requests++;strcpy(s_kind,kind);s_view=VIEW_WAIT;}
static bool question_view(void){return s_view>=VIEW_QUESTION_DRAFT || (s_view==VIEW_WAIT && !strncmp(s_kind,"question-",9));}
static void question_expired(void *unused){s_question_review[0]=0;s_view=VIEW_QUESTION_DRAFT;}
static unsigned s_answer_id, s_handoff_id;
#define requested s_kind
static unsigned s_request_id=10;
static bool s_request_pending;
static SignalHomePage s_home_page;
static SignalHomeIntent s_home_intent;
static bool s_home_review_read;
static int s_home_selected, home_requests, home_cancels;
static bool s_home_left,s_question_expired;
static char s_home_text[901];
''' + confirm_sent + r'''
static void clear_timeout(void) {}
static bool home_view(void) { return (s_view>=VIEW_HOME_LIST && s_view<=VIEW_HOME_HANDOFF) || (s_view==VIEW_WAIT && !strncmp(s_kind,"home-",5)); }
static void home_cancel(void) { home_cancels++;s_home_intent.consumed=true; }
static void home_expired(void *unused) { s_view=VIEW_HOME_RESULT; }
static void home_request(const char *kind) { home_requests++;strcpy(s_kind,kind);s_view=VIEW_WAIT; }
static void home_list(unsigned page) { s_home_page.page=page;home_request("home-list"); }

static bool busy(void) { return s_view==VIEW_WAIT || s_view==VIEW_DICTATION || s_view==VIEW_REVIEW || s_view==VIEW_HOME_REVIEW; }
static void redraw(void) {}
static void flush(void *unused) {}
static void next_request(void) { s_request_id++; }
static void start_timeout(void) { requests++; }
static void signal_utf8_copy(char *out,size_t size,const char *text) { snprintf(out,size,"%s",text); }
static void ask(void) { asks++; }
static void cancel_turn(const char *message) { cancels++;s_view=VIEW_READER; }
static void window_stack_pop(bool animated) { exits++; }
''' + source[source.index('static void fresh_question('):source.index('static void question_request(const char *kind) {')] + request_helper + handlers + r'''
int main(void) {
  s_connected=s_bridge_ready=true;s_view=VIEW_MENU;
  up_click(NULL,NULL);assert(requests==1 && !strcmp(requested,"capture"));
  back_click(NULL,NULL);assert(cancels==1 && s_view==VIEW_MENU);
  down_click(NULL,NULL);assert(requests==2 && !strcmp(requested,"history"));
  s_view=VIEW_HISTORY;s_scroll=0;down_click(NULL,NULL);assert(s_scroll==36 && requests==2);
  up_click(NULL,NULL);assert(s_scroll==0 && requests==2);
  back_click(NULL,NULL);assert(s_view==VIEW_MENU);
  select_click(NULL,NULL);assert(asks==1);
  select_long(NULL,NULL);assert(s_view==VIEW_HELP);
  back_click(NULL,NULL);back_click(NULL,NULL);assert(exits==1);
  s_bridge_ready=false;up_click(NULL,NULL);assert(requests==2 && s_ready_pending);
  s_connected=s_bridge_ready=true;s_view=VIEW_REVIEW;s_scroll=0;
  select_long(NULL,NULL);assert(asks==1 && requests==2 && s_view==VIEW_REVIEW);
  down_click(NULL,NULL);assert(s_scroll==36 && requests==2);
  s_request_id=77;strcpy(s_prompt,"Reviewed original");select_click(NULL,NULL);
  assert(requests==2 && cancels==2); // An older review never confirms on an upgraded watch.
  s_view=VIEW_REVIEW;back_click(NULL,NULL);assert(cancels==3 && s_view==VIEW_MENU);
  s_view=VIEW_REVIEW;s_connected=false;select_click(NULL,NULL);assert(requests==2 && cancels==4);
  s_connected=s_bridge_ready=true;s_view=VIEW_READER;s_status[0]=0;
  strcpy(s_answer,"Saved reply");s_answer_id=77;
  select_long(NULL,NULL);assert(s_handoff_id==77 && requests==2 && asks==1);
  select_click(NULL,NULL);assert(asks==2);
  s_handoff_id=0;s_connected=false;select_long(NULL,NULL);assert(!s_handoff_id && strstr(s_phone_hint,"disconnected"));
  s_view=VIEW_MENU;down_long(NULL,NULL);assert(home_requests==1 && !strcmp(s_kind,"home-list"));
  s_view=VIEW_HOME_LIST;s_home_page.count=1;s_home_page.page=0;s_home_page.pages=2;strcpy(s_home_page.items[0].id,"exact-favorite");
  select_click(NULL,NULL);assert(home_requests==2 && !strcmp(s_kind,"home-open") && !strcmp(s_home_intent.favorite,"exact-favorite"));
  s_view=VIEW_HOME_LIST;down_click(NULL,NULL);assert(s_home_selected==1);select_click(NULL,NULL);assert(s_home_page.page==1 && home_requests==3);
  s_view=VIEW_HOME_DETAIL;strcpy(s_home_intent.action,"turn-on");select_click(NULL,NULL);assert(!strcmp(s_kind,"home-review") && home_requests==4);
  assert(signal_home_intent(&s_home_intent,"exact-favorite","turn-on","nonce",(unsigned)time(NULL)+100,(unsigned)time(NULL)));s_view=VIEW_HOME_REVIEW;
  select_long(NULL,NULL);assert(s_view==VIEW_HOME_REVIEW && home_requests==4);
  select_click(NULL,NULL);assert(!s_home_intent.consumed && home_requests==4);
  s_home_review_read=true;
  select_click(NULL,NULL);assert(s_home_intent.consumed && !strcmp(s_kind,"home-confirm") && home_requests==5);
  select_click(NULL,NULL);assert(home_requests==5);
  // A sent confirm can't be cancelled from the watch: Back leaves to a screen that says it may have run.
  s_request_pending=false; // outbox_sent clears this once the confirm has left the watch
  back_click(NULL,NULL);assert(home_cancels==0 && s_view==VIEW_HOME_RESULT && s_home_left && strstr(s_home_text,"may have run"));
  back_click(NULL,NULL);assert(s_view==VIEW_MENU && home_cancels==0);
  // Before the confirm has left the watch, Back still cancels it.
  s_view=VIEW_WAIT;strcpy(s_kind,"home-confirm");s_request_pending=true;back_click(NULL,NULL);assert(home_cancels==1 && s_view==VIEW_MENU);s_request_pending=false;
  strcpy(s_record_id,"exact-capture");strcpy(s_record_kind,"capture");s_status[0]=0;s_view=VIEW_READER;select_click(NULL,NULL);
  assert(!strcmp(s_context_id,"exact-capture") && !strcmp(s_context_kind,"capture"));
  s_view=VIEW_MENU;select_click(NULL,NULL);assert(!s_context_id[0] && !strcmp(s_context_kind,"none"));
  s_view=VIEW_QUESTION_REVIEW;strcpy(s_question_review,"review");s_question_expires=(unsigned)time(NULL)+120;s_question_read=false;
  select_click(NULL,NULL);assert(question_requests==0);s_question_read=true;select_click(NULL,NULL);assert(question_requests==1 && !strcmp(s_kind,"question-send"));
  select_click(NULL,NULL);assert(question_requests==1);
  s_view=VIEW_QUESTION_DRAFT;s_question_draft[0]=0;s_question_row=0;select_click(NULL,NULL);
  assert(question_requests==2 && !strcmp(s_kind,"question-open"));
  strcpy(s_context_id,"stale");strcpy(s_question_draft,"stale");s_view=VIEW_HELP;select_long(NULL,NULL);
  assert(!s_context_id[0] && !s_question_draft[0] && !strcmp(s_context_kind,"none"));
  puts("PASS actual shortcuts, Home navigation/review/single confirmation, scrolling and Back");
}
'''
with tempfile.TemporaryDirectory() as tmp:
    c = Path(tmp) / 'buttons.c'; c.write_text(program)
    binary = Path(tmp) / 'buttons'
    subprocess.run(['cc', '-std=c99', '-Wall', '-Werror', '-I',str(root/'src/c'),str(c), '-o', str(binary)], check=True)
    subprocess.run([str(binary)], check=True)

# Ask must wait for the negotiated native bridge after a reconnect, even if the
# previous provider configuration is still cached on the watch.
ask = source[source.index('static void ask(void) {'):source.index('\nstatic void local_action(')]
program = r'''#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
#define PBL_MICROPHONE 1
typedef void DictationSession;
typedef int DictationSessionStatus;
enum { DictationSessionStatusSuccess };
enum { VIEW_READER, VIEW_DICTATION };
static bool s_configured,s_connected,s_bridge_ready,s_phone_record,s_confirm,s_question_available;
static int s_view,s_scroll,creates,starts;
static char s_status[160];
static DictationSession *s_dictation;
static bool busy(void){return false;}
static void redraw(void){}
static void cancel_turn(const char *message){snprintf(s_status,sizeof s_status,"%s",message);}
static void dictated(DictationSession *session,DictationSessionStatus status,char *text,void *context){(void)session;(void)status;(void)text;(void)context;}
static DictationSession *dictation_session_create(unsigned size,void (*callback)(DictationSession*,DictationSessionStatus,char*,void*),void *context){(void)size;(void)callback;(void)context;creates++;return (DictationSession*)1;}
static void dictation_session_enable_confirmation(DictationSession *session,bool enabled){(void)session;(void)enabled;}
static void dictation_session_enable_error_dialogs(DictationSession *session,bool enabled){(void)session;(void)enabled;}
static DictationSessionStatus dictation_session_start(DictationSession *session){(void)session;starts++;return DictationSessionStatusSuccess;}
''' + ask + r'''
int main(void){
  s_configured=s_connected=true;s_bridge_ready=false;ask();
  assert(creates==0 && starts==0 && s_view==VIEW_READER && strstr(s_status,"phone"));
  s_bridge_ready=true;s_status[0]=0;ask();assert(creates==0 && starts==0);
  s_question_available=true;ask();
  assert(creates==1 && starts==1 && s_view==VIEW_DICTATION);
  puts("PASS Ask waits for native bridge readiness after reconnect");
}
'''
with tempfile.TemporaryDirectory() as tmp:
    c=Path(tmp)/'ask.c';c.write_text(program)
    binary=Path(tmp)/'ask'
    subprocess.run(['cc','-std=c99','-Wall','-Werror',str(c),'-o',str(binary)],check=True)
    subprocess.run([str(binary)],check=True)

# The actual non-microphone branch creates a scoped native draft without sending
# any inherited transcript, instead of leaving the user at a dead end.
program=r'''#include <assert.h>
#include <stdbool.h>
#include <stdio.h>
#include <string.h>
enum { VIEW_READER,VIEW_DICTATION };
static bool s_configured=true,s_connected=true,s_bridge_ready=true,s_question_available=true,s_phone_record;
static int s_view,s_scroll,opens;
static char s_status[160],s_prompt[401]="Unrelated previous question";
static bool busy(void){return false;}
static void redraw(void){}
static void cancel_turn(const char *message){(void)message;}
static void question_request(const char *kind){assert(!strcmp(kind,"question-open"));opens++;}
'''+ask+r'''
int main(void){ask();assert(opens==1 && !s_prompt[0]);puts("PASS non-microphone Ask opens an exact native draft without an inherited prompt");}
'''
with tempfile.TemporaryDirectory() as tmp:
    c=Path(tmp)/'nonmic.c';c.write_text(program)
    binary=Path(tmp)/'nonmic'
    subprocess.run(['cc','-std=c99','-Wall','-Werror','-Wno-unused-variable',str(c),'-o',str(binary)],check=True)
    subprocess.run([str(binary)],check=True)

# Exercise the real batch walker with sparse source selections. Instrument calls
# so an empty batch must advance without nesting another watch stack frame.
walker = source[source.index('static void next_snapshot(void) {'):source.index('static void sample_done(')]
program = r'''#include <assert.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include "signal_math.h"
static void next_snapshot(void);
static int depth, peak, sends;
void __attribute__((no_instrument_function)) __cyg_profile_func_enter(void *fn, void *caller) {
  if (fn == (void *)next_snapshot) { depth++; if(depth>peak)peak=depth; }
}
void __attribute__((no_instrument_function)) __cyg_profile_func_exit(void *fn, void *caller) {
  if (fn == (void *)next_snapshot) depth--;
}
static bool s_collecting, s_snapshot_pending, s_snapshot_complete, s_sampling;
static int s_stage;
static char s_snapshot[1900];
static const char *selection;
static time_t s_collected_at;
static SignalMotion s_motion;
static struct { int magnetic_heading, compass_status; } s_compass;
static unsigned long long s_compass_received_ms;
enum { CompassStatusCalibrated, CompassStatusCalibrating };
#define TRIG_MAX_ANGLE 65536
static bool enabled(const char *key) { return !strcmp(selection,key); }
typedef struct { unsigned charge_percent; bool is_charging; } BatteryChargeState;
static BatteryChargeState battery_state_service_peek(void) { return (BatteryChargeState){50,false}; }
static time_t day_start(int ago) { return s_collected_at-ago*86400; }
static void append_observation(const char *key,const char *value,const char *unit,const char *status,const char *period,time_t start,time_t end,bool date) {
  if(enabled(key))strcat(s_snapshot,"{}");
}
static void append_observation_ms(const char *key,const char *value,const char *unit,const char *status,const char *period,int64_t start,int64_t end,bool measured,const char *fields,bool date) {
  if(enabled(key))strcat(s_snapshot,"{}");
}
static void minute_history(void) { if(enabled("watch.minute_history"))strcat(s_snapshot,"{}"); }
static void motion_observation(void) { if(enabled("watch.motion"))strcat(s_snapshot,"{}"); (void)s_motion; }
static void cancel_turn(const char *message) { assert(false); }
static void flush(void *unused) { sends++; }
''' + walker + r'''
static void run(const char *key, int expected) {
  selection=key;depth=peak=sends=s_stage=0;s_collecting=true;s_snapshot_pending=false;s_sampling=false;
  next_snapshot();
  while(s_collecting) { assert(s_snapshot_pending);s_snapshot_pending=false;next_snapshot(); }
  assert(sends==expected && s_stage==21 && s_snapshot_complete && peak==1);
}
int main(void) {
  run("",1);run("watch.battery",2);run("watch.motion",1);run("health.steps",9);run("watch.minute_history",2);
  selection="watch.motion";s_stage=20;s_collecting=true;s_snapshot_pending=false;s_sampling=true;
  next_snapshot();assert(s_stage==20 && !s_snapshot_pending);
  s_sampling=false;next_snapshot();assert(s_stage==21 && s_snapshot_pending && !s_collecting);
  puts("PASS sparse capture uses one stack frame, preserves batches and waits for sampling");
}
'''
with tempfile.TemporaryDirectory() as tmp:
    c=Path(tmp)/'capture.c'; c.write_text(program)
    binary=Path(tmp)/'capture'
    subprocess.run(['cc','-std=c99','-Wall','-Werror','-finstrument-functions','-I',str(root/'src/c'),str(c),'-o',str(binary)],check=True)
    subprocess.run([str(binary)],check=True)

# The real focus callbacks retain illumination on return and release it on loss.
focus = source[source.index('static void will_focus('):source.index('static void init(')]
program = '#include <stdbool.h>\n#include <assert.h>\nstatic bool light; static void light_enable(bool on){light=on;}\n' + focus + '\nint main(void){did_focus(true);assert(light);will_focus(true);assert(light);will_focus(false);assert(!light);did_focus(false);assert(!light);did_focus(true);assert(light);}\n'
with tempfile.TemporaryDirectory() as tmp:
    c=Path(tmp)/'focus.c'; c.write_text(program)
    binary=Path(tmp)/'focus'
    subprocess.run(['cc','-std=c99','-Wall','-Werror',str(c),'-o',str(binary)],check=True)
    subprocess.run([str(binary)],check=True)
assert 'window_stack_push(s_window,true); light_enable(true)' in source
assert 'app_focus_service_unsubscribe(); light_enable(false)' in source
print('PASS backlight remains enabled during focus and releases on loss/exit')
