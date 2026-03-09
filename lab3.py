import asyncio
import time
import sys
from googletrans import Translator, LANGUAGES

if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())

translator = Translator()

def CodeLang(lang: str) -> str:
    lang = lang.lower()
    if lang in LANGUAGES:
        return LANGUAGES[lang].capitalize()
    for code, name in LANGUAGES.items():
        if name.lower() == lang:
            return code
    return "Error: Language not found"

async def LangDetect(txt: str):
    try:
        detection = await translator.detect(txt)
        return detection.lang, detection.confidence
    except Exception as e:
        return f"Error: {e}", 0

async def TransLate(text: str, lang: str) -> str:
    dest_code = lang if lang in LANGUAGES else CodeLang(lang)
    try:
        result = await translator.translate(text, dest=dest_code)
        return result.text
    except Exception as e:
        return f"Error: {e}"

async def run_sequential(txt_list, target_lang):
    results = []
    for sentence in txt_list:
        res = await TransLate(sentence, target_lang)
        results.append(res)
    return results

async def run_concurrent(txt_list, target_lang):
    tasks = [TransLate(sentence, target_lang) for sentence in txt_list]
    return await asyncio.gather(*tasks)

async def main():
    file_path = "lab3_var1.txt"
    target_language = "english"
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            full_text = f.read()
            txt_list = [s.strip() for s in full_text.split('.') if s.strip()]
    except FileNotFoundError:
        print(f"Повідомлення про помилку: Файл {file_path} не знайдено.")
        return

    start_sync = time.perf_counter()
    _, _ = await LangDetect(full_text)
    sync_results = await run_sequential(txt_list, target_language) 
    end_sync = time.perf_counter()

    start_async = time.perf_counter()
    orig_lang_code, conf = await LangDetect(full_text) 
    async_results = await run_concurrent(txt_list, target_language) 
    end_async = time.perf_counter()

    print("-" * 50)
    print(f"Ім'я файлу: {file_path}")
    print(f"Кількість символів в тексті: {len(full_text)}")
    print(f"Кількість речень в тексті: {len(txt_list)}")
    print(f"Мова: {CodeLang(orig_lang_code)}, Код: {orig_lang_code}, Confidence: {conf}")
    print(f"Оригінальний текст:\n{full_text}\n")
    
    target_code = target_language if target_language in LANGUAGES else CodeLang(target_language)
    target_name = CodeLang(target_code)
    print(f"Мова перекладу: {target_name}, Код: {target_code}")
    
    print("Переклад тексту:")
    if async_results and "Error:" in async_results[0]:
        print(f"Повідомлення про помилку перекладу: {async_results[0]}")
    else:
        translated_text = ". ".join(async_results) + "."
        print(translated_text)
        
    print(f"\nЧас перекладу по черзі: {end_sync - start_sync:.4f} сек")
    print(f"Час перекладу одночасно (async): {end_async - start_async:.4f} сек")
    print("-" * 50)

if __name__ == "__main__":
    asyncio.run(main())