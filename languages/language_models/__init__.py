"""
AI Judge System — Language Models Directory
Til modellari konfiguratsiyalari
"""
SUPPORTED_MODELS = {
    "uz": {
        "name": "O'zbek tili",
        "model": "uzbek-nlp/uzbek-bert-base",
        "tokenizer": "bert-base-multilingual-cased",
        "script": ["latin", "cyrillic"],
    },
    "ru": {
        "name": "Rus tili",
        "model": "DeepPavlov/rubert-base-cased",
        "tokenizer": "DeepPavlov/rubert-base-cased",
        "script": ["cyrillic"],
    },
    "en": {
        "name": "Ingliz tili",
        "model": "bert-base-uncased",
        "tokenizer": "bert-base-uncased",
        "script": ["latin"],
    },
    "ar": {
        "name": "Arab tili",
        "model": "aubmindlab/bert-base-arabertv02",
        "tokenizer": "aubmindlab/bert-base-arabertv02",
        "script": ["arabic"],
    },
    "multilingual": {
        "name": "Ko'p tilli",
        "model": "xlm-roberta-large",
        "tokenizer": "xlm-roberta-large",
        "script": ["all"],
    },
}
