"""
AI Caption & Hook Generator using OpenAI Whisper
Transcribes audio and generates smart, context-aware hooks
"""
import whisper
import os
from pathlib import Path
import json
import re
from datetime import timedelta

class AIHookGenerator:
    def __init__(self, model_size='base'):
        """
        Initialize Whisper model
        Models: tiny, base, small, medium, large
        base = good balance (speed vs accuracy)
        """
        print(f"[AI] Loading Whisper '{model_size}' model...")
        self.model = whisper.load_model(model_size)
        print(f"[AI] Model loaded!")
    
    def extract_audio(self, video_path, audio_path):
        """Extract audio from video using FFmpeg"""
        import subprocess
        cmd = [
            'ffmpeg', '-y', '-i', str(video_path),
            '-vn', '-acodec', 'pcm_s16le', '-ar', '16000',
            '-ac', '1', str(audio_path)
        ]
        subprocess.run(cmd, capture_output=True)
        return audio_path.exists()
    
    def transcribe(self, video_path):
        """Transcribe video audio to text with timestamps"""
        # Extract audio
        audio_path = Path('/tmp') / f"{Path(video_path).stem}.wav"
        
        if not self.extract_audio(video_path, audio_path):
            print("[AI] Audio extraction failed")
            return None
        
        print(f"[AI] Transcribing audio...")
        result = self.model.transcribe(str(audio_path), language='en')
        
        # Cleanup
        audio_path.unlink(missing_ok=True)
        
        return result
    
    def generate_srt(self, segments, output_path):
        """Generate SRT subtitle file from Whisper segments"""
        with open(output_path, 'w', encoding='utf-8') as f:
            for i, seg in enumerate(segments, 1):
                start = self._format_timestamp(seg['start'])
                end = self._format_timestamp(seg['end'])
                text = seg['text'].strip()
                
                f.write(f"{i}\n")
                f.write(f"{start} --> {end}\n")
                f.write(f"{text}\n\n")
        
        print(f"[AI] SRT generated: {output_path}")
    
    def _format_timestamp(self, seconds):
        """Convert seconds to SRT timestamp format"""
        td = timedelta(seconds=seconds)
        hours = td.seconds // 3600
        minutes = (td.seconds % 3600) // 60
        secs = td.seconds % 60
        millis = td.microseconds // 1000
        return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
    
    def generate_smart_hook(self, transcript_text):
        """Generate context-aware hook from transcript"""
        text = transcript_text.lower()
        
        # Detect key moments/actions
        hooks = []
        
        # Action verbs
        if any(word in text for word in ['jump', 'flip', 'leap']):
            hooks.append("WAIT FOR THE JUMP")
        if any(word in text for word in ['crash', 'hit', 'smash']):
            hooks.append("YOU WON'T BELIEVE THE IMPACT")
        if any(word in text for word in ['save', 'rescue', 'catch']):
            hooks.append("THE SAVE AT THE END IS INSANE")
        if any(word in text for word in ['dance', 'move', 'groove']):
            hooks.append("THE MOVES WILL BLOW YOUR MIND")
        if any(word in text for word in ['fail', 'mistake', 'wrong']):
            hooks.append("THIS WENT HORRIBLY WRONG")
        if any(word in text for word in ['win', 'victory', 'success']):
            hooks.append("THE COMEBACK IS UNREAL")
        
        # Emotional moments
        if any(word in text for word in ['amazing', 'incredible', 'unbelievable']):
            hooks.append("YOU HAVE TO SEE THIS")
        if any(word in text for word in ['funny', 'hilarious', 'laugh']):
            hooks.append("TRY NOT TO LAUGH")
        if any(word in text for word in ['scary', 'terrifying', 'fear']):
            hooks.append("THIS IS TOO INTENSE")
        
        # Animals
        if any(word in text for word in ['dog', 'puppy']):
            hooks.append("THIS DOG BROKE THE INTERNET")
        if any(word in text for word in ['cat', 'kitten']):
            hooks.append("CATS AREN'T SUPPOSED TO DO THIS")
        if any(word in text for word in ['bird', 'parrot']):
            hooks.append("WHAT THIS BIRD DOES IS INSANE")
        
        # Fallback: extract most interesting phrase
        if not hooks:
            words = text.split()[:5]  # First 5 words
            if len(words) >= 3:
                hook = ' '.join(words[:3]).upper()
                hooks.append(f"{hook} — WATCH TILL THE END")
        
        # Return best hook or generic
        if hooks:
            import random
            return random.choice(hooks)
        return "YOU WON'T BELIEVE THIS"
    
    def process_video(self, video_path, output_srt_path):
        """Full pipeline: transcribe + generate SRT + smart hook"""
        result = self.transcribe(video_path)
        
        if not result:
            return None, "YOU WON'T BELIEVE THIS"
        
        # Generate SRT
        self.generate_srt(result['segments'], output_srt_path)
        
        # Generate smart hook
        full_text = result['text']
        hook = self.generate_smart_hook(full_text)
        
        return str(output_srt_path), hook

# CLI usage
if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python ai_hooks.py <video_path> <output_srt_path>")
        sys.exit(1)
    
    video_path = sys.argv[1]
    srt_path = sys.argv[2]
    
    generator = AIHookGenerator(model_size='base')
    srt_file, hook = generator.process_video(video_path, srt_path)
    
    print(f"[AI] Hook: {hook}")
    print(f"[AI] SRT: {srt_file}")
    
    # Write hook to file for bash script to read
    hook_file = Path(srt_path).parent / f"{Path(srt_path).stem}_hook.txt"
    hook_file.write_text(hook)
    print(f"[AI] Hook saved: {hook_file}")
