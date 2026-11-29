import argparse
import logging
from pathlib import Path

import gradio as gr

from ..inference.load_model import LoadedModel, add_model_arguments, load_model
from ..preprocessing.audio_loader import AudioLoadError
from . import components


STYLE = Path(__file__).with_name("studio.css")
logger = logging.getLogger(__name__)

WAVE_HEIGHTS = (12, 19, 14, 28, 41, 27, 56, 72, 47, 85, 113, 75, 46, 69, 97, 66,
                34, 48, 73, 53, 97, 118, 80, 50, 62, 40, 29, 40, 22, 14, 18, 10)


def build_app(loaded: LoadedModel, manifest: Path) -> gr.Blocks:
    def run(audio):
        try:
            return components.transcribe(loaded, audio)
        except AudioLoadError as error:
            raise gr.Error("Audio tidak dapat dibaca. Unggah berkas WAV lain atau rekam ulang.") from error
        except ValueError as error:
            if str(error).startswith(("Belum ada audio", "Audio kosong")):
                raise gr.Error(str(error)) from error
            raise gr.Error("Audio tidak dapat diproses. Coba rekaman yang lebih panjang atau unggah WAV lain.") from error
        except RuntimeError as error:
            logger.exception("Model gagal menjalankan inferensi")
            raise gr.Error("Transkripsi gagal diproses. Coba lagi dengan rekaman yang lebih pendek.") from error

    examples = components.example_audio(manifest)
    example_names = [(Path(path).name, index) for index, (path, _) in enumerate(examples)]

    def select_example(index):
        if index is None:
            return None, "", "", ""
        path, reference_text = examples[index]
        try:
            audio_bytes = Path(path).read_bytes()
        except OSError as error:
            raise gr.Error("Contoh audio tidak dapat dibuka. Pilih contoh lain atau unggah WAV.") from error
        return audio_bytes, reference_text, "", ""

    wave = "".join(f'<span style="--bar-height:{height}"></span>' for height in WAVE_HEIGHTS)
    diamonds = "<span></span>" * 56
    accent = "#ebbb83"
    palette = {
        "body_background_fill": "#0b1624",
        "body_text_color": "#edf4fa",
        "body_text_color_subdued": "#aec0d0",
        "background_fill_primary": "#152638",
        "background_fill_secondary": "#1b2e43",
        "border_color_primary": "#3b536a",
        "link_text_color": accent,
        "input_background_fill": "#101e2e",
        "input_border_color": "#3b536a",
        "input_placeholder_color": "#a1b5c8",
        "block_background_fill": "#152638",
        "block_label_text_color": "#e1ebf4",
        "block_title_text_color": "#edf4fa",
        "button_primary_background_fill": accent,
        "button_primary_background_fill_hover": "#f6c998",
        "button_primary_text_color": "#22180f",
        "button_secondary_background_fill": "#253c53",
        "button_secondary_background_fill_hover": "#304c66",
        "button_secondary_text_color": "#edf4fa",
    }
    theme = gr.themes.Base().set(
        color_accent=accent, **palette, **{f"{key}_dark": value for key, value in palette.items()},
    )
    with gr.Blocks(title="Sundanese ASR", theme=theme, css_paths=STYLE) as app:
        gr.HTML(f"""
            <header class="asr-banner">
                <div class="asr-ornament" aria-hidden="true">{diamonds}</div>
                <div class="asr-banner-copy">
                    <h1>Transkripsi<br>bahasa Sunda</h1>
                    <p>Unggah berkas WAV atau rekam dari mikrofon.</p>
                </div>
                <div class="asr-wave" aria-hidden="true">{wave}</div>
            </header>
        """, elem_id="asr-hero", padding=False)
        with gr.Row(elem_id="asr-workspace"):
            with gr.Column(scale=5, min_width=0, elem_classes="asr-panel"):
                gr.Markdown("## Audio masukan", elem_classes="asr-heading")
                audio = gr.Audio(
                    sources=["upload", "microphone"], type="numpy", label="Audio masukan",
                    show_label=False, elem_id="asr-audio",
                    waveform_options=gr.WaveformOptions(
                        waveform_color="#8cc1d3", waveform_progress_color=accent,
                    ),
                )
                button = gr.Button("Transkripsikan", variant="primary", elem_id="asr-submit")
                example = gr.Dropdown(
                    choices=example_names, value=None, label="Contoh data uji",
                    filterable=False, visible=bool(examples), elem_id="asr-examples",
                )
            with gr.Column(scale=6, min_width=0, elem_classes="asr-panel"):
                gr.Markdown("## Hasil transkripsi", elem_classes="asr-heading")
                text = gr.Textbox(
                    label="Hasil transkripsi", show_label=False, lines=4, max_lines=8,
                    interactive=False, show_copy_button=True, elem_id="asr-result",
                    placeholder="Masukkan audio, lalu pilih Transkripsikan.",
                )
                details = gr.Markdown(elem_id="asr-metrics")
                reference = gr.Textbox(
                    label="Transkripsi referensi", lines=2, max_lines=6, interactive=False,
                    visible=bool(examples), placeholder="Pilih contoh data uji.",
                    elem_id="asr-reference",
                )
        with gr.Accordion("Informasi model", open=False, elem_id="asr-model"):
            gr.Markdown(components.model_card(loaded))

        button.click(run, inputs=audio, outputs=[text, details], api_name="transcribe")
        if examples:
            example.input(select_example, inputs=example, outputs=[audio, reference, text, details],
                          api_name=False, show_progress="hidden")
        gr.on(
            triggers=[audio.upload, audio.stop_recording, audio.clear],
            fn=lambda: ("", "", "", None), outputs=[text, details, reference, example],
            api_name=False, show_progress="hidden",
        )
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
