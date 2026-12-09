import os
import random
import pysrt
from concurrent.futures import ThreadPoolExecutor, as_completed # اضافه شدن as_completed
from tqdm import tqdm # کتابخانه نوار پیشرفت
from moviepy import VideoFileClip, AudioFileClip, CompositeAudioClip
from subliminal import download_best_subtitles, save_subtitles, Video
from babelfish import Language
from deep_translator import GoogleTranslator

# ... بقیه تنظیمات مثل قبل ...
VIDEO_PATH = "Piper.2016.mp4"
AUDIO_TAG_PATH = "tag.mp3"
OUTPUT_VIDEO_PATH = "film_nahayi.mp4"
TARGET_LANG = 'fa'
SUB_SEARCH_LANG = 'eng'

# --- تابع ترجمه اصلاح شده با نوار پیشرفت ---

def translate_subtitle(srt_path, target_lang='fa'):
    if not srt_path or not os.path.exists(srt_path):
        return None

    print(f"\n--- شروع ترجمه زیرنویس: {os.path.basename(srt_path)} ---")
    subs = pysrt.open(srt_path, encoding='utf-8')
    translator = GoogleTranslator(source='auto', target=target_lang)
    
    all_texts = [sub.text for sub in subs]
    batch_size = 80 
    batches = [all_texts[i:i + batch_size] for i in range(0, len(all_texts), batch_size)]
    
    # لیستی برای نگه داشتن نتایج به ترتیب درست
    results = [None] * len(batches)

    def translate_chunk(index, chunk):
        try:
            return index, translator.translate_batch(chunk)
        except Exception as e:
            return index, chunk

    # استفاده از tqdm برای نمایش نوار پیشرفت
    with ThreadPoolExecutor(max_workers=5) as executor:
        # ساخت لیست تسک‌ها
        futures = [executor.submit(translate_chunk, i, batch) for i, batch in enumerate(batches)]
        
        # نمایش نوار پیشرفت
        # desc: متن کنار نوار، total: تعداد کل بسته‌ها
        with tqdm(total=len(batches), desc="در حال ترجمه (Google)", unit="بسته", colour='green') as pbar:
            for future in as_completed(futures):
                index, translated_batch = future.result()
                results[index] = translated_batch
                pbar.update(1) # جلو بردن نوار

    # تخت کردن لیست (Flatten)
    flat_results = [item for sublist in results for item in sublist]

    # جایگزینی در فایل
    for index, sub in enumerate(subs):
        if index < len(flat_results):
            sub.text = flat_results[index]

    new_filename = srt_path.replace('.srt', f'.{target_lang}.srt')
    subs.save(new_filename, encoding='utf-8')
    print(f"✅ ترجمه با موفقیت تمام شد.")
    return new_filename

# --- بقیه توابع (download و add_watermark) دقیقا مثل کد قبلی هستند ---

def download_english_subtitle(video_path):
    print(f"--- در حال جستجوی زیرنویس برای: {video_path} ---")
    try:
        video = Video.fromname(video_path)
        best_subtitles = download_best_subtitles([video], {Language(SUB_SEARCH_LANG)})
        if video in best_subtitles and best_subtitles[video]:
            save_subtitles(video, [best_subtitles[video][0]])
            base_name = os.path.splitext(video_path)[0]
            expected_srt = base_name + ".srt"
            if not os.path.exists(expected_srt):
                expected_srt = base_name + ".en.srt"
            return expected_srt
        return None
    except: return None

def add_audio_watermark(video_path, tag_path, output_path, num_tags=4):
    print("\n--- در حال پردازش ویدیو و صداگذاری (رندر) ---")
    video_clip = VideoFileClip(video_path)
    tag_clip = AudioFileClip(tag_path)
    video_duration = video_clip.duration
    audio_clips = [video_clip.audio]
    random_times = [random.uniform(1, max(1, video_duration - tag_clip.duration - 1)) for _ in range(num_tags)]
    
    for t in random_times:
        audio_clips.append(tag_clip.with_start(t))
    
    final_audio = CompositeAudioClip(audio_clips)
    final_video = video_clip.with_audio(final_audio)
    
    # MoviePy خودش یک نوار پیشرفت برای رندر ویدیو نشان می‌دهد
    final_video.write_videofile(output_path, codec="libx264", audio_codec="aac")

if __name__ == "__main__":
    eng_sub = download_english_subtitle(VIDEO_PATH)
    if eng_sub:
        translate_subtitle(eng_sub, target_lang=TARGET_LANG)
    
    if os.path.exists(VIDEO_PATH) and os.path.exists(AUDIO_TAG_PATH):
        add_audio_watermark(VIDEO_PATH, AUDIO_TAG_PATH, OUTPUT_VIDEO_PATH, num_tags=4)