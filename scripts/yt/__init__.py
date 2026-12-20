"""YouTube upload helpers for scripts/youtube_upload.py.

metadata.py  episode JSON -> upload jobs (title, description, tags, files)
schedule.py  publish-time slots
ledger.py    record of what is already on YouTube, so reruns skip it
api.py       the only module that talks to Google (imports the Google libraries lazily)
"""
