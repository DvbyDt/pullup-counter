# Pull-up Counter

A sophisticated computer vision application that automatically counts pull-ups from video input using OpenCV and MediaPipe pose estimation.

## Features

✨ **Core Functionality**
- Automatic pull-up detection and counting
- Real-time pose estimation using MediaPipe
- Configurable detection thresholds
- State machine-based counting logic

🎨 **User Interface**
- Visual threshold indicators
- Real-time FPS counter
- Debug information overlay
- Pull-up notification animations
- Pose skeleton visualization

⚙️ **Configuration**
- Command-line argument support
- Flexible video input (any format)
- Optional video output with annotations
- Adjustable rotation for phone videos
- Tunable detection parameters

📊 **Robustness**
- Landmark visibility checking
- Comprehensive error handling
- Logging with multiple verbosity levels
- Input validation

## Requirements

```bash
pip install opencv-python mediapipe numpy
```

Or using the virtual environment:
```bash
source my_env/bin/activate  # On macOS/Linux
# or
my_env\Scripts\activate  # On Windows
pip install opencv-python mediapipe numpy
```

## Quick Start

### Basic Usage

```bash
python PullupCounter.py
```

This will run with the default test video included in the repository.

### Command-Line Arguments

```bash
python PullupCounter.py [OPTIONS]
```

**Options:**
- `-v, --video PATH` - Path to input video file (default: test_video.mp4)
- `-r, --rotate {0,1,2}` - Rotation: 0=90°CW, 1=180°, 2=90°CCW (default: 2)
- `--top-threshold FLOAT` - Y-threshold for top position (default: 0.68)
- `--bottom-threshold FLOAT` - Y-threshold for bottom position (default: 0.70)
- `--no-display` - Run without display window (prints results to console)

### Examples

**Use your own video:**
```bash
python PullupCounter.py -v /path/to/your/video.mp4 -r 0
```

**Adjust thresholds:**
```bash
python PullupCounter.py --top-threshold 0.65 --bottom-threshold 0.75
```

**Run without display (headless mode):**
```bash
python PullupCounter.py --no-display
```

## Command-Line Arguments

### Required Arguments
- `video_path` - Path to input video file

### Optional Arguments

#### Video Processing
- `-o, --output PATH` - Save annotated output video
- `-r, --rotate {0,1,2}` - Rotate video (0=90°CW, 1=180°, 2=90°CCW)

#### Detection Thresholds
- `--top-threshold FLOAT` - Y-threshold for top position (default: 0.68)
  - Lower value = higher position required
  - Range: 0.0 to 1.0
- `--bottom-threshold FLOAT` - Y-threshold for bottom position (default: 0.70)
  - Higher value = lower position required
  - Range: 0.0 to 1.0

#### Pose Detection
- `--detection-confidence FLOAT` - Minimum detection confidence (default: 0.5)
- `--tracking-confidence FLOAT` - Minimum tracking confidence (default: 0.5)
- `--model-complexity {0,1,2}` - Model complexity (default: 1)
  - 0 = Light (fastest, least accurate)
  - 1 = Full (balanced)
  - 2 = Heavy (slowest, most accurate)

#### Display Options
- `--no-fps` - Hide FPS counter
- `--no-debug` - Hide debug information (shoulder Y, state)
- `--verbose` - Enable verbose logging

## Usage Examples

### Example 1: Basic counting with rotation
```bash
python PullupCounter.py ~/Downloads/pullup_video.mp4 --rotate 0
```

### Example 2: Calibrating thresholds
```bash
# Start with debug info visible to see shoulder Y values
python PullupCounter.py video.mp4

# Observe the shoulder Y values at:
# - Top of pull-up (chin above bar)
# - Bottom of pull-up (arms fully extended)

# Adjust thresholds based on observations
python PullupCounter.py video.mp4 --top-threshold 0.60 --bottom-threshold 0.75
```

### Example 3: Processing and saving output
```bash
python PullupCounter.py input.mp4 -o annotated_output.mp4 --rotate 0
```

### Example 4: High accuracy mode
```bash
python PullupCounter.py video.mp4 \
  --model-complexity 2 \
  --detection-confidence 0.7 \
  --tracking-confidence 0.7
```

## How It Works

### 1. Pose Detection
The application uses MediaPipe's pose estimation to track 33 body landmarks in real-time, focusing on shoulder positions.

### 2. State Machine
Pull-ups are detected using a two-state machine:

- **DOWN State**: User is at bottom position (arms extended)
  - Transitions to UP when shoulders pass the top threshold
  
- **UP State**: User is at top position (chin above bar)
  - Transitions to DOWN when shoulders pass the bottom threshold
  - Increments counter on this transition

### 3. Threshold System
The Y-coordinate system in videos goes from 0 (top) to 1 (bottom):
- **Top Threshold** (e.g., 0.68): Shoulders must be above this line at peak
- **Bottom Threshold** (e.g., 0.70): Shoulders must be below this line at bottom

The small difference (0.02) creates a "dead zone" that prevents rapid state oscillations and ensures a full range of motion.

## Calibration Guide

### Step 1: Run with default settings
```bash
python PullupCounter.py video.mp4 --rotate 0
```

### Step 2: Observe shoulder Y values
Watch the "Shoulder Y" reading in the bottom-left corner during the video.

### Step 3: Record key values
- Note the Y value when you're at the **top** of a pull-up
- Note the Y value when you're at the **bottom** of a pull-up

### Step 4: Adjust thresholds
Set thresholds slightly beyond these observed values:
```bash
python PullupCounter.py video.mp4 \
  --top-threshold [slightly less than top Y value] \
  --bottom-threshold [slightly more than bottom Y value]
```

### Example:
If you observe:
- Top position: Y = 0.65
- Bottom position: Y = 0.72

Set:
```bash
python PullupCounter.py video.mp4 --top-threshold 0.63 --bottom-threshold 0.74
```

## Code Architecture

### Class Structure

#### Configuration Classes (Dataclasses)
- `VideoConfig` - Video input/output settings
- `PoseConfig` - MediaPipe pose detection parameters
- `ThresholdConfig` - Pull-up detection thresholds
- `DisplayConfig` - UI display options

#### Enums
- `PullupState` - State machine states (DOWN, UP)

#### Core Classes
- `FPSCounter` - Tracks and calculates frame rate
- `PullupCounter` - Main application class

### Key Methods

#### PullupCounter
- `run()` - Main processing loop
- `_process_frame()` - Frame preprocessing and rotation
- `_get_shoulder_position()` - Extract shoulder landmarks
- `_update_pullup_state()` - State machine logic
- `_draw_ui()` - Render all UI elements
- `_draw_threshold_lines()` - Visual threshold indicators

## Improvements Over Original

### Code Quality
✅ **Type hints** throughout for better IDE support and type checking  
✅ **Dataclasses** for configuration management  
✅ **Enums** for state representation  
✅ **Comprehensive docstrings** following Google style  
✅ **Logging** instead of print statements  
✅ **Error handling** with proper exception management  

### Architecture
✅ **Object-oriented design** with clear separation of concerns  
✅ **Single Responsibility Principle** - each class has one job  
✅ **Dependency injection** for configuration  
✅ **Resource management** with proper cleanup  

### Features
✅ **Command-line interface** with argparse  
✅ **FPS counter** for performance monitoring  
✅ **Video output** capability  
✅ **Landmark visibility checking** for robustness  
✅ **Configurable display elements**  
✅ **Better UI** with background for messages  
✅ **Threshold labels** on visual indicators  

### Maintainability
✅ **Modular design** - easy to extend  
✅ **Testable** - methods are small and focused  
✅ **Documented** - clear usage instructions  
✅ **Validated** - input validation with meaningful errors  

## Troubleshooting

### Issue: Pull-ups not being counted
**Solution**: Calibrate thresholds using the debug info. Make sure:
- Top threshold is lower than bottom threshold
- There's enough difference (0.02-0.05) between them
- Landmarks are visible (check debug output)

### Issue: Video appears sideways
**Solution**: Use the `--rotate` option:
```bash
python PullupCounter.py video.mp4 --rotate 0  # Try 0, 1, or 2
```

### Issue: Slow performance
**Solution**: Reduce model complexity:
```bash
python PullupCounter.py video.mp4 --model-complexity 0
```

### Issue: Landmarks not detected
**Solution**: 
- Ensure good lighting in video
- Make sure full body is visible
- Try increasing detection confidence:
```bash
python PullupCounter.py video.mp4 --detection-confidence 0.3
```

### Issue: False positives (counting when not a pull-up)
**Solution**: Increase the gap between thresholds:
```bash
python PullupCounter.py video.mp4 --top-threshold 0.60 --bottom-threshold 0.75
```

## Controls

- **Q** - Quit the application
- **Window Close Button** - Also quits gracefully

## Performance Notes

- **FPS**: Typically 15-30 FPS on modern computers
- **Model Complexity**:
  - 0: ~30 FPS, good for real-time
  - 1: ~20 FPS, balanced (default)
  - 2: ~10 FPS, most accurate
- **Video output** may slow processing by 10-20%

## Future Enhancements

Potential improvements:
- [ ] Support for webcam/live video input
- [ ] Multiple exercise types (chin-ups, dips, etc.)
- [ ] Statistics export (CSV, JSON)
- [ ] Web interface
- [ ] Mobile app version
- [ ] Form analysis (detecting partial reps)
- [ ] Rep tempo tracking
- [ ] Rest timer between sets
- [ ] Workout session recording

## License

MIT License - feel free to use and modify as needed.

## Author

Dhruv Vashist  
February 2026

---

For questions or issues, please check the troubleshooting section above or review the inline code documentation.
