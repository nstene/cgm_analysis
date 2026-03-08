# CGM Analysis

## Description

A project for continuous glucose monitoring (CGM) data analysis. It includes data loader, sensor anomalies detection, 
glycemic features computation as well as detection of glycemic events and phenotyping dawn phenomenon and nocturnal 
hypoglycemy.

Supports .parquet and .csv file formats.

___

## Quick Start

### Installing for local development

1. **Clone the repo** 

```bash
git clone https://github.com/nstene/cgm_analysis.git
```

2. **Set up virtual environment**

```bash
python -m venv /path/to/new/virtual/environment
```

Then activate it
```bash
source <venv>/bin/activate  # Linux/Mac
<venv>\Scripts\activate   # Windows
```
with <venv> the path to the directory containing the virtual environment.<br />
More info on https://docs.python.org/3/library/venv.html.

And install the requirements

```bash
pip install -r /path/to/requirements.txt
```

## Example usage

### Command Line
```commandline
python main.py --fp <filepath>
```

```python
from main import run_analysis

fp = r"C:\Users\natha\Documents\projects\EnoHealth\cgm_data\cgm_full_dataset.csv"
run_analysis(fp=fp)
```