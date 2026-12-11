"""
Phoneme Detection — Vocametrix API example

Detects phonemes in speech audio. Returns predicted phoneme with confidence
and top-N alternative predictions.

Supported languages: French, Estonian
Response keys use lowercase_snake_case (Python-backed service).

Upload pattern: POST /api/assignFileId → POST /api/analyze-phonemes-live
Auth: X-API-Key header

Usage:
    python 07_phoneme_detection.py path/to/audio.wav
    python 07_phoneme_detection.py path/to/audio.wav --language et-EE
    python 07_phoneme_detection.py path/to/audio.wav --model baseline

French model: logatome-adultes-champion by default (logatomes and isolated
syllables, adult speakers); --model baseline for continuous speech.
"""

import os
import argparse
import requests
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '..', '.env'))
API_KEY = os.environ['VOCAMETRIX_API_KEY']
BASE_URL = 'https://platform.vocametrix.com'
HEADERS = {'X-API-Key': API_KEY}


def assign_file_id(audio_path: str) -> str:
    with open(audio_path, 'rb') as f:
        r = requests.post(
            f'{BASE_URL}/api/assignFileId',
            headers=HEADERS,
            files={'audio': f},
        )
    r.raise_for_status()
    return r.json()['fileId']


def detect_phoneme(audio_path: str, language: str = 'fr-FR',
                   model: str = 'logatome-adultes-champion') -> dict:
    file_id = assign_file_id(audio_path)
    body = {'fileId': file_id, 'language': language}
    if model != 'baseline':  # without "model" the server uses its baseline model
        body['model'] = model
    r = requests.post(
        f'{BASE_URL}/api/analyze-phonemes-live',
        headers=HEADERS,
        json=body,
    )
    r.raise_for_status()
    return r.json()


def print_results(results: dict):
    # Python-backed service returns lowercase_snake_case keys
    print('\n=== Phoneme Detection Results ===')
    print(f"Predicted phoneme: {results.get('predicted_phoneme', results.get('predicted_vowel', 'N/A'))}")
    print(f"Confidence:        {results.get('confidence', 'N/A')}")
    print(f"Language:          {results.get('language', 'N/A')}")

    alternatives = results.get('top_predictions', results.get('alternatives', []))
    if alternatives:
        print('\nTop predictions:')
        for alt in alternatives[:5]:
            phoneme = alt.get('phoneme', alt.get('label', '?'))
            prob = alt.get('probability', alt.get('confidence', '?'))
            print(f"  {phoneme:8s}  {prob}")

    if 'processed_at' in results:
        print(f"\nProcessed at: {results['processed_at']}")


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Phoneme detection')
    parser.add_argument('audio', help='Path to WAV file')
    parser.add_argument('--language', default='fr-FR', choices=['fr-FR', 'et-EE'],
                        help='Language code: fr-FR (French) or et-EE (Estonian)')
    parser.add_argument('--model', default='logatome-adultes-champion',
                        choices=['logatome-adultes-champion', 'baseline'],
                        help='French model: logatome-adultes-champion (default) or baseline (continuous speech)')
    args = parser.parse_args()

    results = detect_phoneme(args.audio, args.language, args.model)
    print_results(results)
