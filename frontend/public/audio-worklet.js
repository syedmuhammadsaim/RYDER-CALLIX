// AudioWorkletProcessor that downsamples microphone audio to 16 kHz mono
// signed 16-bit PCM and reports the current RMS level for voice activity.
//
// Runs on the audio rendering thread. Posts ~32 ms chunks to the main thread.

class PCMCaptureProcessor extends AudioWorkletProcessor {
  constructor(options) {
    super();
    const opts = (options && options.processorOptions) || {};
    this.targetRate = opts.targetSampleRate || 16000;
    this.ratio = sampleRate / this.targetRate;
    this.pos = 0;
    this.out = [];
    this.chunkSize = 512;
    this.rms = 0;
  }

  process(inputs) {
    const input = inputs[0];
    if (!input || !input[0]) return true;
    const ch = input[0];

    let sum = 0;
    for (let i = 0; i < ch.length; i++) sum += ch[i] * ch[i];
    const frameRms = Math.sqrt(sum / ch.length);
    // Light smoothing so the VAD does not flicker on single frames.
    this.rms = this.rms * 0.8 + frameRms * 0.2;

    while (this.pos < ch.length) {
      const i0 = Math.floor(this.pos);
      const frac = this.pos - i0;
      const s0 = ch[i0];
      const s1 = i0 + 1 < ch.length ? ch[i0 + 1] : s0;
      this.out.push(s0 + (s1 - s0) * frac);
      this.pos += this.ratio;
      if (this.out.length >= this.chunkSize) {
        const pcm = new Int16Array(this.out.length);
        for (let j = 0; j < this.out.length; j++) {
          const s = Math.max(-1, Math.min(1, this.out[j]));
          pcm[j] = s < 0 ? s * 0x8000 : s * 0x7fff;
        }
        this.port.postMessage(
          { type: "pcm", pcm: pcm.buffer, rms: this.rms },
          [pcm.buffer]
        );
        this.out = [];
      }
    }
    this.pos -= ch.length;
    return true;
  }
}

registerProcessor("pcm-capture-processor", PCMCaptureProcessor);
