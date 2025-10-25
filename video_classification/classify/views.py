from django.shortcuts import render
from .inference import predict_video
from django.core.files.storage import FileSystemStorage
from django.conf import settings
from django.http import StreamingHttpResponse, FileResponse, Http404
import os
import re
import subprocess


def home(request):
    return render(request, "index.html")


def convert_video_ffmpeg(input_path, output_path):
    """Convert video to web-compatible H.264 MP4 using FFmpeg"""
    try:
        print(f"\n{'=' * 60}")
        print(f"Starting video conversion with FFmpeg...")
        print(f"Input: {input_path}")
        print(f"Output: {output_path}")
        print(f"{'=' * 60}\n")

        # Check if ffmpeg is available
        try:
            subprocess.run(['ffmpeg', '-version'], capture_output=True, check=True, timeout=5)
            print("✓ FFmpeg found")
        except (FileNotFoundError, subprocess.TimeoutExpired):
            print("✗ FFmpeg not found in PATH")
            print("Please install FFmpeg or add it to your PATH")
            return False

        # Convert video with web-compatible settings
        cmd = [
            'ffmpeg',
            '-i', input_path,
            '-c:v', 'libx264',  # H.264 video codec
            '-profile:v', 'baseline',  # Baseline profile for max compatibility
            '-level', '3.0',  # Level 3.0
            '-pix_fmt', 'yuv420p',  # Pixel format for compatibility
            '-preset', 'fast',  # Fast encoding
            '-crf', '23',  # Quality (18-28 range, 23 is good)
            '-c:a', 'aac',  # AAC audio codec
            '-b:a', '128k',  # Audio bitrate
            '-ar', '44100',  # Audio sample rate
            '-movflags', '+faststart',  # Enable streaming
            '-y',  # Overwrite output
            output_path
        ]

        print("Running FFmpeg conversion...")
        result = subprocess.run(
            cmd,
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )

        if result.returncode == 0:
            print(f"\n{'=' * 60}")
            print(f"✓ Video converted successfully!")
            print(f"Output file size: {os.path.getsize(output_path)} bytes")
            print(f"{'=' * 60}\n")
            return True
        else:
            print(f"\n{'=' * 60}")
            print(f"✗ FFmpeg conversion failed!")
            print(f"Error: {result.stderr[:500]}")
            print(f"{'=' * 60}\n")
            return False

    except subprocess.TimeoutExpired:
        print("\n✗ FFmpeg conversion timed out (video too large or slow)")
        return False
    except Exception as e:
        print(f"\n✗ Conversion error: {str(e)}")
        import traceback
        traceback.print_exc()
        return False


def convert_video_moviepy(input_path, output_path):
    """Convert video to web-compatible H.264 MP4 using MoviePy"""
    print(f"\n{'=' * 60}")
    print("Attempting MoviePy conversion...")

    try:
        print("Trying: from moviepy.editor import VideoFileClip")
        from moviepy.editor import VideoFileClip
        print("✓ Import successful!")
    except ImportError as e:
        print(f"✗ Import failed: {e}")
        try:
            print("Trying: from moviepy import VideoFileClip")
            from moviepy import VideoFileClip
            print("✓ Import successful!")
        except ImportError as e2:
            print(f"✗ Import failed: {e2}")
            print(f"{'=' * 60}\n")
            return False

    try:
        print(f"Input: {input_path}")
        print(f"Output: {output_path}")
        print(f"{'=' * 60}\n")

        # Load video
        print("Loading video file...")
        clip = VideoFileClip(input_path)
        print(f"✓ Video loaded: {clip.duration}s, {clip.size}")

        # Write with web-compatible settings
        print("Starting conversion...")
        clip.write_videofile(
            output_path,
            codec='libx264',
            audio_codec='aac',
            temp_audiofile='temp-audio.m4a',
            remove_temp=True,
            preset='fast',
            ffmpeg_params=[
                '-profile:v', 'baseline',
                '-level', '3.0',
                '-pix_fmt', 'yuv420p',
                '-movflags', '+faststart'
            ]
        )

        clip.close()

        print(f"\n{'=' * 60}")
        print(f"✓ Video converted successfully!")
        print(f"Output file size: {os.path.getsize(output_path)} bytes")
        print(f"{'=' * 60}\n")
        return True

    except Exception as e:
        print(f"\n{'=' * 60}")
        print(f"✗ MoviePy conversion error: {str(e)}")
        print(f"{'=' * 60}\n")
        import traceback
        traceback.print_exc()
        return False


def predict(request):
    if request.method == "POST" and request.FILES.get("video"):
        video = request.FILES["video"]
        fs = FileSystemStorage()
        filename = fs.save(video.name, video)
        video_path = fs.path(filename)

        # Create converted filename
        name_without_ext = os.path.splitext(filename)[0]
        converted_filename = f"{name_without_ext}_web.mp4"
        converted_path = os.path.join(settings.MEDIA_ROOT, converted_filename)

        print(f"\n{'=' * 60}")
        print(f"Processing video: {filename}")
        print(f"Original file size: {os.path.getsize(video_path)} bytes")
        print(f"{'=' * 60}")

        # Try FFmpeg first, then MoviePy
        conversion_success = convert_video_ffmpeg(video_path, converted_path)

        if not conversion_success:
            print("Trying MoviePy as fallback...")
            conversion_success = convert_video_moviepy(video_path, converted_path)

        if not conversion_success:
            print("\n" + "=" * 60)
            print("⚠ Neither FFmpeg nor MoviePy available!")
            print("Install one of:")
            print("  1. FFmpeg: Download from https://www.gyan.dev/ffmpeg/builds/")
            print("  2. MoviePy: pip install moviepy")
            print("=" * 60 + "\n")

        if conversion_success and os.path.exists(converted_path):
            # Use converted video for display
            display_filename = converted_filename
            inference_path = video_path
            print("✓ Using converted video for web display")
            print(f"✓ Converted file: {converted_filename}")
        else:
            # Use original video
            display_filename = filename
            inference_path = video_path
            print("⚠ Using original video (conversion unavailable)")

        mime_type = "video/mp4"

        # Run prediction
        print(f"\nRunning AI prediction...")
        result = predict_video(inference_path)
        print(f"Result: {result}\n")

        return render(request, "index.html", {
            "result": result,
            "mime_type": mime_type,
            "filename": display_filename
        })

    return render(request, "index.html")


def stream_video(request, filename):
    """Stream video with range request support"""
    video_path = os.path.join(settings.MEDIA_ROOT, filename)

    if not os.path.exists(video_path):
        raise Http404("Video not found")

    file_size = os.path.getsize(video_path)
    content_type = "video/mp4"

    range_header = request.META.get('HTTP_RANGE', '').strip()
    range_match = re.match(r'bytes=(\d+)-(\d*)', range_header)

    if range_match:
        start = int(range_match.group(1))
        end = int(range_match.group(2)) if range_match.group(2) else file_size - 1

        if start >= file_size:
            return StreamingHttpResponse(status=416)

        length = end - start + 1

        def file_iterator(file_path, offset, chunk_size=8192):
            with open(file_path, 'rb') as f:
                f.seek(offset)
                remaining = length
                while remaining > 0:
                    chunk = f.read(min(chunk_size, remaining))
                    if not chunk:
                        break
                    remaining -= len(chunk)
                    yield chunk

        response = StreamingHttpResponse(
            file_iterator(video_path, start),
            status=206,
            content_type=content_type
        )
        response['Content-Length'] = str(length)
        response['Content-Range'] = f'bytes {start}-{end}/{file_size}'
        response['Accept-Ranges'] = 'bytes'

    else:
        response = FileResponse(open(video_path, 'rb'), content_type=content_type)
        response['Content-Length'] = str(file_size)
        response['Accept-Ranges'] = 'bytes'

    return response