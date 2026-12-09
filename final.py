# --- بخش اول: وارد کردن ابزارها ---
# pip install moviepy subliminal pysrt deep-translator  اینو قبل اجرا باید بزنی
# اینجا داریم به پایتون می‌گیم که چه ابزارهایی رو لازم داریم
import os  # برای کار با فایل‌های ویندوز
import random  # برای انتخاب زمان‌های شانسی و رندوم
import pysrt  # ابزار مخصوص خوندن فایل‌های زیرنویس
# from moviepy.editor import VideoFileClip, AudioFileClip, CompositeAudioClip  # ابزار اصلی ادیت فیلم و صدا
from moviepy import VideoFileClip, AudioFileClip, CompositeAudioClip
from subliminal import download_best_subtitles, save_subtitles, Video  # ابزار دانلود زیرنویس
from babelfish import Language  # برای تشخیص زبان‌ها
from deep_translator import GoogleTranslator  # مترجم گوگل برای ترجمه متن‌ها

# --- بخش دوم: تنظیمات ---
# اینجا اسم فایل‌هات رو بنویس. دقیقاً باید هم‌نام فایلی باشه که داری
VIDEO_PATH = "Rick.And.Morty.S01.E01.720.mkv"         # اسم فیلمت رو اینجا بنویس
AUDIO_TAG_PATH = "tag.mp3"       # اسم اون فایل صوتی که می‌خوای بندازی رو فیلم
OUTPUT_VIDEO_PATH = "film_nahayi.mp4" # اسم فایلی که آخر سر ساخته میشه
TARGET_LANGUAGES = ['fas']           # زبانی که می‌خوای ترجمه بشه (fa یعنی فارسی)

# --- بخش سوم: توابع (کارهای اصلی) ---

def download_english_subtitle(video_path):
    print(f"--- دارم می‌گردم دنبال زیرنویس انگلیسی برای: {video_path} ---")
    
    # اسکن ویدیو
    video = Video.fromname(video_path)
    
    # دانلود بهترین زیرنویس (استفاده از 'eng' به جای 'en' برای جلوگیری از ارور قبلی)
    best_subtitles = download_best_subtitles([video], {Language('eng')})
    
    if video in best_subtitles and best_subtitles[video]:
        # ذخیره زیرنویس
        save_subtitles(video, [best_subtitles[video][0]])
        print("ایول! زیرنویس پیدا و دانلود شد.")
        
        # اصلاح اصلی اینجاست: 
        # اسم فایل زیرنویس معمولاً همان اسم ویدیو است که پسوندش .srt شده
        # ما از os.path برای جدا کردن پسوند استفاده می‌کنیم
        base_name = os.path.splitext(video_path)[0]
        srt_filename = base_name + ".srt"
        
        # چک می‌کنیم اگر فایل با اسم زبان ساخته شده بود (مثلا Piper.2016.en.srt)
        if not os.path.exists(srt_filename):
            srt_filename = base_name + ".en.srt"
            
        return srt_filename
    else:
        print("متاسفانه زیرنویسی پیدا نشد.")
        return None
    
def translate_subtitle(srt_path, target_lang='fas'):
    if not srt_path:
        return None

    print(f"--- شروع ترجمه سریع زیرنویس... ---")
    subs = pysrt.open(srt_path, encoding='utf-8')
    translator = GoogleTranslator(source='auto', target=target_lang)

    # استخراج تمام متن‌ها در یک لیست
    all_texts = [sub.text for sub in subs]
    
    # تنظیم اندازه دسته‌ها (مثلاً هر ۵۰ خط با هم)
    batch_size = 80 
    translated_texts = []

    print(f"تعداد کل خطوط: {len(all_texts)}")

    try:
        for i in range(0, len(all_texts), batch_size):
            # جدا کردن یک دسته از متن‌ها
            batch = all_texts[i : i + batch_size]
            
            # ترجمه دسته به صورت یکجا
            # متد translate_batch بسیار سریع‌تر از translate تکی است
            translated_batch = translator.translate_batch(batch)
            translated_texts.extend(translated_batch)
            
            print(f"پیشرفت: {min(i + batch_size, len(all_texts))} از {len(all_texts)} خط ترجمه شد...")

        # جایگزینی متن‌های ترجمه شده در فایل اصلی
        for index, sub in enumerate(subs):
            sub.text = translated_texts[index]

        # ذخیره فایل نهایی
        new_filename = srt_path.replace('.srt', f'.{target_lang}.srt')
        subs.save(new_filename, encoding='utf-8')
        print(f"تموم شد! زیرنویس فارسی آماده شد: {new_filename}")
        return new_filename

    except Exception as e:
        print(f"یک خطای غیرمنتظره رخ داد: {e}")
        # در صورت خطا، فایل را تا هرجا که ترجمه شده ذخیره کن
        new_filename = srt_path.replace('.srt', f'.{target_lang}.srt')
        subs.save(new_filename, encoding='utf-8')
        return new_filename


def add_audio_watermark(video_path, tag_path, output_path, num_tags=5):
    # این تابع کارش اینه: اون فایل صوتی تبلیغت رو چند بار رندوم می‌چسبونه به فیلم
    print("--- دارم کارهای ویدیویی و صوتی رو انجام میدم ---")
    
    # فیلم و فایل صوتی رو بارگذاری می‌کنه
    video_clip = VideoFileClip(video_path)
    tag_clip = AudioFileClip(tag_path)
    
    # مدت زمان کل فیلم رو می‌گیره
    video_duration = video_clip.duration
    
    # یه لیست درست می‌کنیم برای صداها. اولین صدا، صدای خودِ فیلمه که نباید حذف شه
    audio_clips = [video_clip.audio]
    
    # اینجا ۵ تا زمان شانسی انتخاب می‌کنیم (که کجای فیلم تبلیغ پخش شه)
    random_times = []
    for _ in range(num_tags):
        # زمان رو جوری انتخاب می‌کنه که از اول تا آخر فیلم باشه
        t = random.uniform(1, video_duration - tag_clip.duration - 1)
        random_times.append(t)
    
    print(f"تگ صوتی قراره تو این ثانیه‌ها پخش بشه: {[int(t) for t in random_times]}")
    
    # حالا تو اون زمان‌های شانسی، صدای تبلیغ رو اضافه می‌کنه به لیست صداها
    for t in random_times:
        audio_clips.append(tag_clip.set_start(t))
    
    # همه صداها (صدای اصلی + تبلیغ‌ها) رو با هم قاطی می‌کنه
    final_audio = CompositeAudioClip(audio_clips)
    
    # صدای جدید رو می‌چسبونه به تصویر فیلم
    final_video = video_clip.set_audio(final_audio)
    
    # و تمام! فایل نهایی رو می‌سازه (این مرحله یکم طول می‌کشه چون داره رندر می‌کنه)
    final_video.write_videofile(output_path, codec="libx264", audio_codec="aac")
    print("تبریک! فیلم نهایی آماده شد.")

# --- بخش چهارم: دکمه استارت ---
# وقتی برنامه رو اجرا می‌کنی، از اینجا شروع می‌کنه
if __name__ == "__main__":
    
    # ۱. اول میره سراغ دانلود زیرنویس
    eng_sub_path = download_english_subtitle(VIDEO_PATH)
    
    # ۲. اگه زیرنویس دانلود شد، میره سراغ ترجمه
    if eng_sub_path:
        # اینجا می‌گیم به فارسی ترجمه‌ش کن
        translate_subtitle(eng_sub_path, target_lang='fa')
    
    # ۳. چک می‌کنه اگه فایل فیلم و تگ صوتی سر جاشون بود، میره برای ساخت فیلم نهایی
    if os.path.exists(VIDEO_PATH) and os.path.exists(AUDIO_TAG_PATH):
        # عدد ۴ یعنی ۴ بار تگ صوتی رو بنداز رو فیلم
        add_audio_watermark(VIDEO_PATH, AUDIO_TAG_PATH, OUTPUT_VIDEO_PATH, num_tags=4)
    else:
        print("خطا: داداش فایل فیلم یا فایل تگ صوتی رو پیدا نکردم. اسمشون رو چک کن.")