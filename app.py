import os
from flask import Flask, jsonify, request
from youtube_transcript_api import YouTubeTranscriptApi

app = Flask(__name__)


@app.get("/")
def health():
    return jsonify({
        "status": "ok",
        "service": "youtube-transcript-api"
    })


@app.get("/transcript")
def transcript():
    video_id = request.args.get("videoId", "").strip()

    if not video_id:
        return jsonify({
            "success": False,
            "error": "The videoId query parameter is required."
        }), 400

    try:
        transcript_items = YouTubeTranscriptApi().fetch(
            video_id,
            languages=["en"]
        )

        segments = [
            {
                "text": item.text,
                "start": item.start,
                "duration": item.duration
            }
            for item in transcript_items
        ]

        transcript_text = " ".join(
            item["text"].strip()
            for item in segments
            if item["text"].strip()
        )

        return jsonify({
            "success": True,
            "videoId": video_id,
            "transcript": transcript_text,
            "segments": segments
        })

    except Exception as error:
        return jsonify({
            "success": False,
            "videoId": video_id,
            "error": str(error),
            "errorType": type(error).__name__
        }), 500


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 10000))
    app.run(host="0.0.0.0", port=port)
