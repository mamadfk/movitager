import os
import subprocess

# تنظیمات پیشفرض
INPUT_DIR = os.path.join(os.path.dirname(__file__), 'input')
VIDEO_EXTENSIONS = ['.mp4', '.mkv', '.avi', '.mov']
AUDIO_EXTENSIONS = ['.mp3', '.aac', '.wav', '.ogg']
SUBTITLE_EXTENSIONS = ['.srt', '.ass', '.ssa', '.vtt']

def main():
    # بررسی وجود پوشه اینپوت
    if not os.path.exists(INPUT_DIR):
        print("❌ پوشه 'input' در کنار اسکریپت وجود ندارد!")
        print("لطفا یک پوشه به نام input بسازید و فایلها را در آن قرار دهید")
        return

    # پیدا کردن فایل ویدیویی
    video_files = []
    audio_files = []
    subtitle_files = []

    for filename in os.listdir(INPUT_DIR):
        filepath = os.path.join(INPUT_DIR, filename)
        if not os.path.isfile(filepath):
            continue

        name, ext = os.path.splitext(filename)
        ext = ext.lower()

        if ext in VIDEO_EXTENSIONS:
            video_files.append(filepath)
        elif ext in AUDIO_EXTENSIONS and filename.startswith('audio_'):
            lang = name.split('_')[1]
            audio_files.append({'path': filepath, 'lang': lang})
        elif ext in SUBTITLE_EXTENSIONS and filename.startswith('sub_'):
            lang = name.split('_')[1]
            subtitle_files.append({'path': filepath, 'lang': lang})

    # بررسی فایل ویدیو
    if len(video_files) != 1:
        print("❌ باید دقیقا یک فایل ویدیویی در پوشه input وجود داشته باشد")
        return

    # ساخت نام خروجی
    base_name = os.path.splitext(os.path.basename(video_files[0]))[0]
    output_file = os.path.join(os.path.dirname(__file__), f"{base_name}_mix.mkv")

    # ساخت دستور ffmpeg
    cmd = ['ffmpeg', '-i', video_files[0]]
    metadata = []

    # اضافه کردن صداها
    for audio in audio_files:
        cmd += ['-i', audio['path']]
        metadata.append(('a', audio['lang']))

    # اضافه کردن زیرنویسها
    for sub in subtitle_files:
        cmd += ['-i', sub['path']]
        metadata.append(('s', sub['lang']))

    # مپینگ استریمها
    cmd += ['-map', '0']
    for i in range(len(audio_files) + len(subtitle_files)):
        cmd += ['-map', str(i + 1)]

    # متادیتاها
    audio_idx = 0
    sub_idx = 0
    for stream_type, lang in metadata:
        if stream_type == 'a':
            cmd += [f'-metadata:s:a:{audio_idx}', f'language={lang}']
            audio_idx += 1
        elif stream_type == 's':
            cmd += [f'-metadata:s:s:{sub_idx}', f'language={lang}']
            sub_idx += 1

    cmd += ['-c', 'copy', output_file]

    # اجرا
    try:
        subprocess.run(cmd, check=True)
        print(f"✅ فایل {os.path.basename(output_file)} با موفقیت ساخته شد!")
    except subprocess.CalledProcessError as e:
        print(f"❌ خطا در پردازش: {e}")
    except Exception as e:
        print(f"❌ خطای ناشناخته: {e}")

if __name__ == '__main__':
    main()