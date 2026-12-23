# voice_tts.py
# Voice generation using ZONOS3-Mini built-in voices (Apache-2.0 weights)
# Model: Zyphra/ZONOS3-Mini-transformers
# Runs on CPU in GitHub Actions (no GPU).
# Built-in Spanish voices: Ximena (female), Rodrigo (male).

import argparse
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_PROMO_DIR = os.path.dirname(os.path.dirname(_HERE))
if _PROMO_DIR not in sys.path:
    sys.path.insert(0, _PROMO_DIR)

import config

SPANISH_VOICES = ("Ximena", "Rodrigo")


def generate_voice(text=None, voice=None, output_path=None, language=None):
    """Generate speech with a ZONOS3-Mini built-in voice.

    Args:
        text: Text to speak (default: config.VOICE_TEXT)
        voice: Built-in voice name (default: config.VOICE_NAME)
        output_path: Output WAV path (default: config.VOICE_OUTPUT)
        language: Language code (default: config.VOICE_LANGUAGE)

    Returns:
        str: Path to the generated WAV file
    """
    if text is None:
        text = config.VOICE_TEXT
    if voice is None:
        voice = config.VOICE_NAME
    if output_path is None:
        output_path = config.VOICE_OUTPUT
    if language is None:
        language = config.VOICE_LANGUAGE

    from huggingface_hub import hf_hub_download
    from safetensors.torch import load_file
    from transformers import AutoModelForTextToWaveform, AutoProcessor
    import torch

    torch.set_num_threads(2)

    # The ZAC-1 checkpoint was saved with an older transformers where `hop_length`
    # was a stored field on ZacConfig. In current transformers it is a read-only
    # derived property, so loading fails with "property 'hop_length' has no setter".
    # Make it accept (and ignore) the stored value.
    try:
        from transformers.models.zac.configuration_zac import (
            ZacConfig,
            ZacEncoderConfig,
            ZacDecoderConfig,
        )

        for _cls in (ZacConfig, ZacEncoderConfig, ZacDecoderConfig):
            _prop = getattr(_cls, "hop_length", None)
            if isinstance(_prop, property) and _prop.fset is None:
                _getter = _prop.fget
                setattr(
                    _cls,
                    "hop_length",
                    property(_getter, lambda self, value: None),
                )
    except Exception as _exc:  # pragma: no cover - best effort
        print(f"ZacConfig hop_length patch skipped: {_exc}")

    print(f"Loading {config.ZONOS3_MODEL_ID} ...")
    processor = AutoProcessor.from_pretrained(config.ZONOS3_MODEL_ID)
    model = AutoModelForTextToWaveform.from_pretrained(
        config.ZONOS3_MODEL_ID,
        low_cpu_mem_usage=True,
    )
    model.eval()

    voice_file = hf_hub_download(
        config.ZONOS3_MODEL_ID,
        f"voices/{voice}.safetensors",
    )
    voice_data = load_file(voice_file)
    print(f"Voice loaded: {voice}")

    conversation = [{"role": "user", "content": text}]
    processor_kwargs = {"speaker_reference_codes": [voice_data["codes"]]}
    if language:
        processor_kwargs["language"] = language

    try:
        inputs = processor.apply_chat_template(
            conversation,
            tokenize=True,
            return_dict=True,
            processor_kwargs=processor_kwargs,
        )
    except (TypeError, ValueError) as exc:
        # The native transformers port may not accept the language key.
        if "language" in processor_kwargs:
            print(f"Language key rejected ({exc}); retrying without it")
            processor_kwargs.pop("language")
            inputs = processor.apply_chat_template(
                conversation,
                tokenize=True,
                return_dict=True,
                processor_kwargs=processor_kwargs,
            )
        else:
            raise

    inputs = inputs.to(model.device)
    print("Generating speech...")
    with torch.no_grad():
        outputs = model.generate(**inputs, max_new_tokens=512)
    print("Speech generated; decoding...")
    audio = processor.decode(outputs)

    out_dir = os.path.dirname(output_path)
    if out_dir:
        os.makedirs(out_dir, exist_ok=True)
    processor.save_audio(audio, output_path)
    print(f"Voice saved: {output_path}")
    return output_path


def main():
    parser = argparse.ArgumentParser(description="Generate voice with ZONOS3-Mini")
    parser.add_argument("--text", type=str, default=None)
    parser.add_argument("--voice", type=str, default=None)
    parser.add_argument("--output", type=str, default=None)
    parser.add_argument("--language", type=str, default=None)
    args = parser.parse_args()

    if args.voice and args.voice not in SPANISH_VOICES:
        print(f"Warning: '{args.voice}' is not in Spanish voices {SPANISH_VOICES}")

    out = generate_voice(
        text=args.text,
        voice=args.voice,
        output_path=args.output,
        language=args.language,
    )
    if not os.path.exists(out) or os.path.getsize(out) == 0:
        print(f"ERROR: output file missing or empty: {out}")
        sys.exit(1)


if __name__ == "__main__":
    main()
