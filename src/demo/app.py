import argparse
from pathlib import Path

import gradio as gr

from ..inference.load_model import LoadedModel, add_model_arguments, load_model
from ..preprocessing.audio_loader import AudioLoadError
from . import components


def build_app(loaded: LoadedModel, manifest: Path) -> gr.Blocks:
    def run(audio):
        try:
            return components.transcribe(loaded, audio)
        except (AudioLoadError, ValueError) as error:  # InferenceError is a ValueError
            raise gr.Error(str(error)) from error
        except RuntimeError as error:
            raise gr.Error(f"Model gagal memproses audio: {error}") from error

    with gr.Blocks(title="Sundanese ASR") as app:
        gr.Markdown("# Pengenalan Ucapan Bahasa Sunda\nwav2vec 2.0 + CTC, fine-tuning pada korpus K04 dan K08.")
        gr.Markdown(components.model_card(loaded))
        with gr.Row():
            with gr.Column():
                audio = gr.Audio(sources=["upload", "microphone"], type="numpy", label="Audio (WAV atau mikrofon)")
                reference = gr.Textbox(label="Transkripsi referensi (contoh dari split test)", interactive=False)
                button = gr.Button("Transkripsikan", variant="primary")
            with gr.Column():
                text = gr.Textbox(label="Hasil transkripsi", lines=4)
                details = gr.Markdown()
        examples = components.example_audio(manifest)
        if examples:
            gr.Examples(examples, inputs=[audio, reference], label="Contoh ujaran test")
        button.click(run, inputs=audio, outputs=[text, details], api_name="transcribe")
        audio.clear(lambda: ("", "", ""), outputs=[text, details, reference], show_api=False)
    return app


def main() -> None:
    parser = argparse.ArgumentParser(description="Gradio demo for the Sundanese ASR model")
    add_model_arguments(parser)
    parser.add_argument("--manifest", type=Path, default=Path("data/preprocessed/preprocessed_manifest.csv"),
                        help="source of example utterances")
    parser.add_argument("--port", type=int, default=7860)
    parser.add_argument("--share", action="store_true", help="create a temporary public Gradio link")
    options = parser.parse_args()
    try:
        loaded = load_model(options.checkpoint, options.device, options.decoder)
    except (ValueError, OSError) as error:
        parser.exit(1, f"{error}\n")
    print("warming up the model...", flush=True)
    components.warm_up(loaded)  # the first call of a large model is several times slower
    build_app(loaded, options.manifest).launch(server_name="127.0.0.1", server_port=options.port,
                                               share=options.share, show_error=True)


if __name__ == "__main__":
    main()
