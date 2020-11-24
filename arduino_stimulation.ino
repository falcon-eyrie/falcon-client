/*
 Send TTL pulses when data is received.
TTL1: detection
TTL2: stimulation, pulse 1
TTL3: stimulation, pulse 2
two TTL stimuli are generated to trigger a biphasic stimulation. This is necessary when you cannot program the stimulatior directly. If you can programm the stimulator to send a biphasic current upon 1 trigger (1 TTL pusle) use the script send_det&stim_TTL.ino.
 */

int TTLDetectionPin = 2;     
int TTLStimulationPin = 7;   
int BAUDRATE = 9600;  // bit per second
int ttlDur = 100;    // pulse duration for detection TTL in microsec.
int pulseDurationDoublePulse = 200; // pulse duration of one of the two pulses in the biphasic pulse in microsec.
String buffer;

void setup() {
  pinMode(LED_BUILTIN, OUTPUT);
  pinMode(TTLDetectionPin, OUTPUT);    // declare the TTL pin as output
  pinMode(TTLStimulationPin, OUTPUT);
  Serial.begin(BAUDRATE);     // connect to the serial port at BAUDRATE bits per second
}

void loop () {
  if (Serial.available() >0) {
    //read the incoming byte:
    buffer = Serial.readStringUntil('E');
    
    if(buffer.startsWith("ripple_ontime")){ // detection + stimulation
      generate_detection(TTLDetectionPin, ttlDur);
      double_pulse_stimulation(TTLStimulationPin,pulseDurationDoublePulse);
      
    }else if(buffer.startsWith("ripple_delayed")){ // stimulation
      
      double_pulse_stimulation(TTLStimulationPin,pulseDurationDoublePulse);
      
    }else if (buffer.startsWith("ripple_ontime")) { // detection stim
      
      generate_detection(TTLDetectionPin, ttlDur);
      
      
    }
  } 
}

void generate_detection(int pin, int duration){
  generate_TTL(pin, duration);
}
void double_pulse_stimulation (int pin, int duration) {
  generate_TTL(pin, duration);
  delayMicroseconds(55); 
  generate_TTL(pin,duration);
}
void generate_TTL(int pin, int duration)
{

  digitalWrite(pin, HIGH);
  delayMicroseconds(duration);
  digitalWrite(pin,LOW);

} 
