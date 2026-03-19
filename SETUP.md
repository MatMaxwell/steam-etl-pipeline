Steam Games Data Pipeline — Setup
Requirements

Python 3.10+
SQLite3 (sudo apt install sqlite3)
AWS CLI (sudo snap install aws-cli --classic)

Clone the repo

   git clone https://github.com/MatMaxwell/steam-etl-pipeline

Create and activate a virtual environment

   python3 -m venv venv
   source venv/bin/activate

Install dependencies

   pip install pandas matplotlib boto3 python-dotenv

Configure AWS credentials

   aws configure
Enter your Access Key ID, Secret, region (us-east-2), and format (json).

Create your .env file and place this inside:
    S3_BUCKET=steam-pipeline-matmaxwell2009
    S3_KEY=steam_games.db

Place games_raw.csv inside the data/ folder
Run the pipeline

   python3 main.py