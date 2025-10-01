from flask import Flask, request, render_template
from moviepy.editor import AudioFileClip
from pydub import AudioSegment
from speech_recognition import Recognizer, AudioFile
from pytube import YouTube
import os

app = Flask(__name__)


@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        text = ""
        if 'file' in request.files:
            file = request.files['file']
            if file.filename != '':
                filename = os.path.join('uploads', file.filename)
                file.save(filename)
                text = convert_to_text(filename)

        elif 'url' in request.form:
            url = request.form['url']
            if url:
                yt = YouTube(url)
                video = yt.streams.filter(only_audio=True).first()
                filename = video.download(output_path='uploads')
                text = convert_to_text(filename)

        return render_template('result.html', text=text)

    return render_template('index.html')


def convert_to_text(filepath):
    try:
        if filepath.endswith('.mp4'):
            audio = AudioFileClip(filepath)
            audio.write_audiofile(filepath.replace('.mp4', '.wav'))
            filepath = filepath.replace('.mp4', '.wav')
            audio = AudioSegment.from_file(filepath)
            audio.export(filepath.replace('.wav', '.flac'), format='flac')

        elif filepath.endswith('.mp3'):
            audio = AudioFileClip(filepath)
            audioMp4 = AudioFileClip(filepath)
            filepathMp4 = filepath
            audio.write_audiofile(filepath.replace('.mp3', '.wav'))
            filepath = filepath.replace('.mp3', '.wav')
            audio = AudioSegment.from_file(filepath)
            filepath_flac = filepathMp4.replace('.mp3', '.flac')
            audioMp4.write_audiofile(filepath_flac, codec='flac')

        recognizer = Recognizer()
        with AudioFile(filepath.replace('.wav', '.flac')) as source:
            audio_data = recognizer.record(source)
            text = recognizer.recognize_google(audio_data)

    except Exception as e:
        text = f"Erreur lors de la conversion : {e}"

    finally:
        os.remove(filepath)  # Clean up

    return text


if __name__ == '__main__':
    app.run(debug=True)
