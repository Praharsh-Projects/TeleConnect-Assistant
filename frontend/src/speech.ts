interface RecognitionAlternative {
  transcript: string;
}

interface RecognitionResult {
  readonly 0: RecognitionAlternative;
}

interface RecognitionEventLike {
  results: ArrayLike<RecognitionResult>;
}

interface RecognitionErrorLike {
  error: string;
}

export interface SpeechRecognitionLike {
  lang: string;
  interimResults: boolean;
  continuous: boolean;
  onresult: ((event: RecognitionEventLike) => void) | null;
  onerror: ((event: RecognitionErrorLike) => void) | null;
  start(): void;
  stop(): void;
}

type RecognitionConstructor = new () => SpeechRecognitionLike;
type SpeechWindow = Window & {
  SpeechRecognition?: RecognitionConstructor;
  webkitSpeechRecognition?: RecognitionConstructor;
};

export function speechInputSupported(browser: SpeechWindow = window as SpeechWindow): boolean {
  return Boolean(browser.SpeechRecognition ?? browser.webkitSpeechRecognition);
}

export function startSpeechInput(
  onTranscript: (transcript: string) => void,
  onError: (message: string) => void,
  locale = "en-US",
  browser: SpeechWindow = window as SpeechWindow
): SpeechRecognitionLike | null {
  const Constructor = browser.SpeechRecognition ?? browser.webkitSpeechRecognition;
  if (!Constructor) return null;
  const recognition = new Constructor();
  recognition.lang = locale;
  recognition.interimResults = false;
  recognition.continuous = false;
  recognition.onresult = (event) => onTranscript(event.results[0]?.[0]?.transcript ?? "");
  recognition.onerror = (event) => onError(`Speech recognition failed: ${event.error}`);
  recognition.start();
  return recognition;
}

export function speakText(
  text: string,
  locale = "en-US",
  synthesis: SpeechSynthesis = window.speechSynthesis,
  Utterance: typeof SpeechSynthesisUtterance = SpeechSynthesisUtterance
): SpeechSynthesisUtterance {
  synthesis.cancel();
  const utterance = new Utterance(text);
  utterance.lang = locale;
  utterance.rate = 1;
  synthesis.speak(utterance);
  return utterance;
}
