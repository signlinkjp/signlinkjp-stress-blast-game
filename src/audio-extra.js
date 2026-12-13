// Bounded cinematic spatial audio. Headphones recommended for HRTF; no real vacuum acoustics implied.
let reverbBus=null;const audioDiagnostics={hrtf:false,sampleReady:0,decodeErrors:0};
function spatialConnect(input,x=0,y=0,z=-2,wet=.08){
 const p=audio.createPanner();p.panningModel='HRTF';p.distanceModel='inverse';p.refDistance=1;p.maxDistance=30;p.rolloffFactor=.45;
 p.positionX.value=x;p.positionY.value=y;p.positionZ.value=z;input.connect(p);p.connect(master);audioDiagnostics.hrtf=true;
 if(!reverbBus){const c=audio.createConvolver(),g=audio.createGain();const b=audio.createBuffer(2,Math.floor(audio.sampleRate*.65),audio.sampleRate);let state=17;for(let ch=0;ch<2;ch++){const d=b.getChannelData(ch);for(let i=0;i<d.length;i++){state=(Math.imul(state,1664525)+1013904223)>>>0;d[i]=(state/4294967296*2-1)*Math.pow(1-i/d.length,3)*.28;}}c.buffer=b;g.gain.value=.18;c.connect(g);g.connect(master);reverbBus=c;}
 const send=audio.createGain();send.gain.value=wet;p.connect(send);send.connect(reverbBus);
 return ()=>{input.disconnect();p.disconnect();send.disconnect()};
}
const decodedSamples={};let sampleLoading=false;
function loadSamples(){if(!audio||sampleLoading)return;sampleLoading=true;for(const [name,data] of Object.entries(C_ASSETS.audio||{})){const bytes=Uint8Array.from(atob(data),c=>c.charCodeAt(0));audio.decodeAudioData(bytes.buffer).then(b=>{decodedSamples[name]=b;audioDiagnostics.sampleReady++}).catch(()=>audioDiagnostics.decodeErrors++);}}
function sample(name,x,y,z,delay=0,gain=.32){if(!audio||!settings.sound||!decodedSamples[name])return;const s=audio.createBufferSource(),g=audio.createGain();s.buffer=decodedSamples[name];g.gain.value=gain;s.connect(g);const disconnect=spatialConnect(g,x,y,z,.1);trackNode(s);s.onended=()=>{shotNodes.delete(s);s.disconnect();disconnect()};s.start(audioTime(delay));}
