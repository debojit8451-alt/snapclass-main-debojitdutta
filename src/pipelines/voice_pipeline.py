from resemblyzer import VoiceEncoder, preprocess_wav
import numpy as np
import io
import librosa
import streamlit as st
from pathlib import Path

@st.cache_resource
def load_voice_encoder():

    model_path = (
        Path(__file__).resolve().parents[2]
        / "models"
        / "voice_encoder.pt"
    )

    return VoiceEncoder(
        device="cpu",
        weights_fpath=model_path
    )


def get_voice_embedding(audio_bytes):
    try:
        encoder = load_voice_encoder()

        audio, sr = librosa.load(
            io.BytesIO(audio_bytes),
            sr=16000,
            mono=True
        )

        wav = preprocess_wav(audio, source_sr=sr)

        if len(wav) < 16000:
            st.warning("Please record a longer, clearer voice sample.")
            return None

        embedding = encoder.embed_utterance(wav)

        return embedding.tolist()

    except Exception as e:
        st.error("Voice embedding generation failed.")
        st.exception(e)
        return None


def identity_speaker(
    new_embedding,
    candidates_dict,
    thresold=0.65
):
    if new_embedding is None or not candidates_dict:
        return None, 0.0

    new_embedding = np.asarray(new_embedding)

    best_sid = None
    best_score = -1.0

    for sid, stored_embedding in candidates_dict.items():

        if stored_embedding is None:
            continue

        stored_embedding = np.asarray(stored_embedding)

        denominator = (
            np.linalg.norm(new_embedding)
            * np.linalg.norm(stored_embedding)
        )

        if denominator == 0:
            continue

        similarity = float(
            np.dot(new_embedding, stored_embedding)
            / denominator
        )

        if similarity > best_score:
            best_score = similarity
            best_sid = sid

    if best_score >= thresold:
        return best_sid, best_score

    return None, best_score


def process_bulk_audio(
    audio_bytes,
    candidates_dict,
    thresold=0.65
):
    try:
        encoder = load_voice_encoder()

        audio, sr = librosa.load(
            io.BytesIO(audio_bytes),
            sr=16000,
            mono=True
        )

        segments = librosa.effects.split(
            audio,
            top_db=30
        )

        identified_results = {}

        for start, end in segments:

            if (end - start) < sr * 0.5:
                continue

            segment_audio = audio[start:end]

            wav = preprocess_wav(
                segment_audio,
                source_sr=sr
            )

            if len(wav) == 0:
                continue

            embedding = encoder.embed_utterance(wav)

            sid, score = identity_speaker(
                embedding,
                candidates_dict,
                thresold
            )

            if sid is not None:

                if (
                    sid not in identified_results
                    or score > identified_results[sid]
                ):
                    identified_results[sid] = score

        return identified_results

    except Exception as e:
        st.error("Bulk voice processing failed.")
        st.exception(e)
        return {}