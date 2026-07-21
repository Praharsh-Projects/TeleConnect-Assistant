import { speakText, speechInputSupported, startSpeechInput, type SpeechRecognitionLike } from "./speech";

class RecognitionMock implements SpeechRecognitionLike {
  lang = "";
  interimResults = true;
  continuous = true;
  onresult: SpeechRecognitionLike["onresult"] = null;
  onerror: SpeechRecognitionLike["onerror"] = null;
  start = vi.fn();
  stop = vi.fn();
}

test("detects unsupported speech input", () => {
  expect(speechInputSupported({} as Window)).toBe(false);
});

test("configures and starts browser speech recognition", () => {
  const browser = { SpeechRecognition: RecognitionMock } as unknown as Window;
  const recognition = startSpeechInput(vi.fn(), vi.fn(), "sv-SE", browser) as RecognitionMock;
  expect(recognition.lang).toBe("sv-SE");
  expect(recognition.interimResults).toBe(false);
  expect(recognition.continuous).toBe(false);
  expect(recognition.start).toHaveBeenCalledOnce();
});

test("returns null when speech recognition is unavailable", () => {
  expect(startSpeechInput(vi.fn(), vi.fn(), "en-US", {} as Window)).toBeNull();
});

test("configures TTS output", () => {
  const synthesis = { cancel: vi.fn(), speak: vi.fn() } as unknown as SpeechSynthesis;
  class UtteranceMock {
    lang = "";
    rate = 0;
    constructor(public text: string) {}
  }
  const utterance = speakText(
    "Hello",
    "en-GB",
    synthesis,
    UtteranceMock as unknown as typeof SpeechSynthesisUtterance
  );
  expect(synthesis.cancel).toHaveBeenCalledOnce();
  expect(synthesis.speak).toHaveBeenCalledWith(utterance);
  expect(utterance.lang).toBe("en-GB");
});
