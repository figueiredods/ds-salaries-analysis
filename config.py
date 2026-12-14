from pathlib import Path

# Project root directory (automatically detects location)
BASE_DIR = Path(__file__).resolve().parent

# Main directories
DATA_DIR = BASE_DIR / 'data'
IMAGES_DIR = BASE_DIR / 'images'
SCRIPTS_DIR = BASE_DIR / 'scripts'
README_PATH = BASE_DIR / 'README.md'

# Data file paths
SALARIES_CSV = DATA_DIR / 'ds_salaries.csv'
ISO_CSV = DATA_DIR / 'iso_3166_data.csv'

# Generated chart image paths
EXPERIENCE_CHART = IMAGES_DIR / 'experience_salaries_chart.png'
OFFSHORE_CHART = IMAGES_DIR / 'offshore_salaries_chart.png'
COUNTRY_CHART = IMAGES_DIR / 'country_salaries_chart.png'
COMPANY_SIZE_CHART = IMAGES_DIR / 'company_size_chart.png'
REMOTE_CHART = IMAGES_DIR / 'remote_chart.png'

# Analysis rules
EMPLOYMENT_TYPE = 'FT'      # only full-time contracts have comparable annual salaries
MIN_GROUP_SIZE = 5          # groups smaller than this are hidden from charts/tables

# Category orders and labels
EXPERIENCE_ORDER = ['EN', 'MI', 'SE', 'EX']
EXPERIENCE_LABELS = {
    'EN': 'EN (Entry-level)',
    'MI': 'MI (Mid-level)',
    'SE': 'SE (Senior)',
    'EX': 'EX (Executive)',
}
COMPANY_SIZE_LABELS = {
    'S': 'Small (<50)',
    'M': 'Medium (50 - 250)',
    'L': 'Large (>250)',
}
WORK_MODEL_LABELS = {
    0: 'In-person',
    50: 'Hybrid',
    100: 'Remote',
}
