import os
import random
from glob import glob
from moviepy.editor import VideoFileClip, CompositeAudioClip, AudioFileClip
#from moviepy.video.io.ffmpeg_tools import ffmpeg_compose_many

def add_audio_tags_to_videos(input_folder, audio_tag_path, output_folder="output"):
    # ساخت پوشه خروجی اگر وجود نداشته باشه
    os.makedirs(output_folder, exist_ok=True)
    
    # لیست تمام فایلهای ویدیویی در پوشه ورودی
    video_files = glob(os.path.join(input_folder, "*.*"))
    valid_extensions = ('.mp4', '.avi', '.mov', '.mkv', '.flv')
    video_files = [f for f in video_files if f.lower().endswith(valid_extensions)]
    
    # بارگذاری تگ صوتی
    audio_tag = AudioFileClip(audio_tag_path)
    tag_duration = audio_tag.duration
    
    for video_path in video_files:
        # بارگذاری ویدیو
        video = VideoFileClip(video_path)
        original_audio = video.audio
        
        # محاسبه زمانهای ممکن برای قراردادن تگ
        max_start_time = video.duration - tag_duration
        if max_start_time <= 0:
            continue  # اگر ویدیو کوتاهتر از تگ باشه، رد میشه
            
        start_time = random.uniform(0, max_start_time)
        
        # ایجاد صدای ترکیبی
        audio_tag = audio_tag.set_start(start_time).set_duration(tag_duration)
        audio_tag = audio_tag.volumex(1)  # تنظیم حجم صدا (میتونی تغییر بدی)
        composite_audio = CompositeAudioClip([original_audio, audio_tag])
        
        # اعمال صدای جدید به ویدیو
        final_video = video.set_audio(composite_audio)
        
        # ذخیره ویدیو
        output_path = os.path.join(output_folder, os.path.basename(video_path))
        final_video.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True
        )
        
        # بستن کلیپها برای آزاد کردن منابع
        video.close()
        final_video.close()

if __name__ == "__main__":
    # تنظیمات
    input_folder = "videos"       # پوشه حاوی ویدیوهای اصلی
    audio_tag_path = "tag.mp3"    # مسیر فایل صوتی تگ
    output_folder = "tagged_videos"  # پوشه خروجی
    
    add_audio_tags_to_videos(input_folder, audio_tag_path, output_folder)