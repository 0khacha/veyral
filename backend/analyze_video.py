"""
Main CLI Application - Viral Video Analyzer

Command-line interface for analyzing short-form videos and generating
actionable recommendations for virality optimization.

Usage:
    python analyze_video.py --input video.mp4 --output report.json

Author: Viral Video Optimizer Team
"""

import argparse
import json
import sys
import logging
from pathlib import Path
from typing import Dict
from tqdm import tqdm
import time

# Import analysis modules
from video_processor import VideoProcessor
from hook_analyzer import HookAnalyzer
from pacing_analyzer import PacingAnalyzer
from caption_analyzer import CaptionAnalyzer
from recommender import RecommendationEngine
from utils import convert_numpy_types
import config

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format=config.LOG_FORMAT
)
logger = logging.getLogger(__name__)


class VideoAnalyzer:
    """
    Main orchestrator for video analysis pipeline.
    """
    
    def __init__(self, verbose: bool = False):
        """
        Initialize the video analyzer.
        
        Args:
            verbose: Enable verbose logging
        """
        if verbose:
            logging.getLogger().setLevel(logging.DEBUG)
        
        self.hook_analyzer = HookAnalyzer()
        self.pacing_analyzer = PacingAnalyzer()
        self.caption_analyzer = CaptionAnalyzer()
        self.recommender = RecommendationEngine()
    
    def validate_video(self, video_path: str) -> bool:
        """
        Validate video file.
        
        Args:
            video_path: Path to video file
            
        Returns:
            True if valid, False otherwise
        """
        path = Path(video_path)
        
        if not path.exists():
            logger.error(f"Video file not found: {video_path}")
            return False
        
        if path.suffix.lower() not in config.SUPPORTED_VIDEO_FORMATS:
            logger.error(f"Unsupported video format: {path.suffix}")
            logger.error(f"Supported formats: {', '.join(config.SUPPORTED_VIDEO_FORMATS)}")
            return False
        
        return True
    
    def calculate_overall_score(self, hook_score: float, pacing_score: float, 
                               caption_score: float) -> float:
        """
        Calculate weighted overall viral score.
        
        Args:
            hook_score: Hook analysis score
            pacing_score: Pacing analysis score
            caption_score: Caption analysis score
            
        Returns:
            Overall score (0-100)
        """
        overall = (
            hook_score * (config.SCORE_WEIGHTS['hook'] / 100) +
            pacing_score * (config.SCORE_WEIGHTS['pacing'] / 100) +
            caption_score * (config.SCORE_WEIGHTS['caption'] / 100)
        )
        return round(overall, 1)
    
    def analyze_video(self, video_path: str, content_type: str = 'general') -> Dict:
        """
        Perform complete video analysis.
        
        Args:
            video_path: Path to video file
            content_type: Type of content (general, tutorial, comedy, etc.)
            
        Returns:
            Complete analysis results
        """
        logger.info(f"Starting analysis of: {video_path}")
        start_time = time.time()
        
        # Validate video
        if not self.validate_video(video_path):
            raise ValueError("Invalid video file")
        
        with VideoProcessor(video_path) as processor:
            # Get video info
            video_info = processor.get_video_info()
            logger.info(f"Video duration: {video_info['duration']:.2f}s")
            
            # Progress bar setup
            with tqdm(total=100, desc="Analyzing video", unit="%") as pbar:
                
                # Step 1: Extract frames (20%)
                pbar.set_description("Extracting frames")
                hook_frames = processor.extract_first_n_seconds(config.DEFAULT_HOOK_DURATION)
                all_frames = processor.extract_frames(sample_rate=5)  # Sample every 5th frame
                pbar.update(20)
                
                # Step 2: Basic video processing (10%)
                pbar.set_description("Detecting faces and motion")
                basic_hook_data = processor.analyze_hook()
                pbar.update(10)
                
                # Step 3: Hook analysis (25%)
                pbar.set_description("Analyzing hook (first 3 seconds)")
                hook_analysis = self.hook_analyzer.analyze_hook(
                    video_path,
                    hook_frames,
                    basic_hook_data,
                    basic_hook_data['motion_intensity']
                )
                pbar.update(25)
                
                # Step 4: Pacing analysis (25%)
                pbar.set_description("Analyzing pacing and retention")
                pacing_analysis = self.pacing_analyzer.analyze_pacing(
                    all_frames,
                    video_info['fps'],
                    video_info['duration'],
                    content_type
                )
                pbar.update(25)
                
                # Step 5: Caption analysis (15%)
                pbar.set_description("Analyzing captions and text")
                caption_analysis = self.caption_analyzer.analyze_captions(all_frames)
                pbar.update(15)
                
                # Step 6: Calculate overall score (5%)
                pbar.set_description("Calculating scores")
                overall_score = self.calculate_overall_score(
                    hook_analysis['hook_score'],
                    pacing_analysis['pacing_score'],
                    caption_analysis['caption_score']
                )
                pbar.update(5)
        
        # Generate recommendations
        logger.info("Generating recommendations...")
        analysis_results = {
            'overall_score': overall_score,
            'hook_analysis': hook_analysis,
            'pacing_analysis': pacing_analysis,
            'caption_analysis': caption_analysis
        }
        
        recommendations = self.recommender.generate_recommendations(analysis_results)
        
        # Compile final results
        elapsed_time = time.time() - start_time
        
        results = {
            'video_info': video_info,
            'overall_score': overall_score,
            'scores': {
                'hook_score': hook_analysis['hook_score'],
                'pacing_score': pacing_analysis['pacing_score'],
                'caption_score': caption_analysis['caption_score']
            },
            'hook_analysis': hook_analysis,
            'pacing_analysis': pacing_analysis,
            'caption_analysis': caption_analysis,
            'recommendations': recommendations['recommendations'],
            'viral_prediction': recommendations['viral_prediction'],
            'analysis_time': round(elapsed_time, 2),
            'content_type': content_type
        }
        
        logger.info(f"Analysis complete in {elapsed_time:.2f}s")
        logger.info(f"Overall viral score: {overall_score}/100")
        
        return results
    
    def save_results(self, results: Dict, output_path: str):
        """
        Save analysis results to JSON file.
        
        Args:
            results: Analysis results
            output_path: Output file path
        """
        # Convert numpy types to native Python types for JSON serialization
        results = convert_numpy_types(results)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(results, f, indent=2, ensure_ascii=False)
        
        logger.info(f"Results saved to: {output_path}")
    
    def print_results(self, results: Dict):
        """
        Print human-readable results to console.
        
        Args:
            results: Analysis results
        """
        print("\n" + "="*70)
        print("🎬 VIRAL VIDEO ANALYSIS REPORT")
        print("="*70)
        
        # Video info
        info = results['video_info']
        print(f"\n📹 Video: {info['filename']}")
        print(f"   Duration: {info['duration']:.2f}s | Resolution: {info['resolution']} | FPS: {info['fps']:.1f}")
        
        # Overall score
        overall = results['overall_score']
        print(f"\n🎯 OVERALL VIRAL SCORE: {overall}/100")
        
        # Score bar
        bar_length = int(overall / 2)
        bar = "█" * bar_length + "░" * (50 - bar_length)
        print(f"   [{bar}]")
        
        # Individual scores
        scores = results['scores']
        print(f"\n📊 Score Breakdown:")
        print(f"   Hook (First 3s):  {scores['hook_score']}/100")
        print(f"   Pacing:           {scores['pacing_score']}/100")
        print(f"   Captions:         {scores['caption_score']}/100")
        
        # Viral prediction
        print(f"\n🚀 Viral Prediction: {results['viral_prediction']}")
        
        # Recommendations
        print(f"\n💡 TOP RECOMMENDATIONS:")
        for i, rec in enumerate(results['recommendations'][:7], 1):
            print(f"\n   {i}. {rec}")
        
        print("\n" + "="*70)
        print(f"⏱️  Analysis completed in {results['analysis_time']:.2f} seconds")
        print("="*70 + "\n")


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Analyze short-form videos for viral potential',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python analyze_video.py --input my_video.mp4
  python analyze_video.py --input video.mp4 --output report.json --verbose
  python analyze_video.py --input tutorial.mp4 --type tutorial
        """
    )
    
    parser.add_argument(
        '--input', '-i',
        required=True,
        help='Path to video file (MP4, MOV, etc.)'
    )
    
    parser.add_argument(
        '--output', '-o',
        help='Output JSON file path (default: <video_name>_analysis.json)'
    )
    
    parser.add_argument(
        '--type', '-t',
        default='general',
        choices=['general', 'tutorial', 'comedy', 'educational', 'entertainment'],
        help='Content type (default: general)'
    )
    
    parser.add_argument(
        '--verbose', '-v',
        action='store_true',
        help='Enable verbose logging'
    )
    
    parser.add_argument(
        '--json-only',
        action='store_true',
        help='Only save JSON, don\'t print to console'
    )
    
    args = parser.parse_args()
    
    # Determine output path
    if args.output:
        output_path = args.output
    else:
        video_path = Path(args.input)
        output_path = video_path.stem + '_analysis.json'
    
    try:
        # Run analysis
        analyzer = VideoAnalyzer(verbose=args.verbose)
        results = analyzer.analyze_video(args.input, args.type)
        
        # Save results
        analyzer.save_results(results, output_path)
        
        # Print results (unless json-only)
        if not args.json_only:
            analyzer.print_results(results)
        
        print(f"✅ Full analysis saved to: {output_path}")
        
    except Exception as e:
        logger.error(f"Analysis failed: {e}")
        if args.verbose:
            import traceback
            traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
