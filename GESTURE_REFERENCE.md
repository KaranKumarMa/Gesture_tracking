# Quick Gesture Reference Guide

## Gesture Detection System - Quick Reference

### Single Finger Gestures

| Gesture | How to Do It | Color | Confidence |
|---------|------------|-------|------------|
| ✊ **FIST** | Clench all fingers into a fist | Red | 99% |
| 👍 **THUMBS UP** | Only thumb extended, other fingers folded | Orange | 99% |
| ☝ **POINTING** | Only index finger extended | Red | 99% |
| 🖕 **MIDDLE** | Only middle finger extended | Pink | 95% |
| RING UP | Only ring finger extended | Purple | 90% |
| 🤏 **PINKY** | Only pinky finger extended | Yellow | 90% |

### Two Finger Gestures

| Gesture | How to Do It | Color | Confidence |
|---------|------------|-------|------------|
| ✌ **PEACE** | Index + Middle fingers extended (others folded) | Cyan | 99% |
| 🤌 **PINCH** | Thumb + Index extended (others folded) | Purple | 95% |
| ☎ **CALL ME** | Thumb + Pinky extended (others folded) | Yellow | 95% |
| 🤘 **ROCK** | Index + Pinky extended (others folded) | Light Blue | 99% |
| TWO FINGERS | Index + Middle extended (without thumb) | Light Gray | 85% |

### Three Finger Gestures

| Gesture | How to Do It | Color | Confidence |
|---------|------------|-------|------------|
| 🖐 **3-FINGERS** | Thumb + Index + Middle extended | Orange | 95% |
| 3️⃣ **THREE** | Index + Middle + Ring extended (no thumb) | Green | 95% |
| 🤟 **SPIDERMAN** | Index + Middle + Pinky extended (no thumb/ring) | Purple | 90% |

### Four Finger Gestures

| Gesture | How to Do It | Color | Confidence |
|---------|------------|-------|------------|
| 4️⃣ **FOUR FINGERS** | Index + Middle + Ring + Pinky (no thumb) | Red-Pink | 98% |
| FOUR + THUMB | Thumb + any 3 other fingers | Light Purple | 90% |

### Full Hand Gesture

| Gesture | How to Do It | Color | Confidence |
|---------|------------|-------|------------|
| ✋ **OPEN PALM** | All 5 fingers extended | Green | 99% |

---

## Real-Time Display Information

### What You'll See On Screen:

```
┌─────────────────────────────────────┐
│ ✌ PEACE (95%) [RIGHT]              │  ← Main gesture with confidence & hand type
├─────────────────────────────────────┤
│ T:✗ | I:✓ | M:✓ | R:✗ | P:✗       │  ← Finger status (✓ extended, ✗ folded)
├─────────────────────────────────────┤
│ Distance: 450mm                     │  ← 3D depth info (if available)
│ Size: 120x150px                     │  ← Hand size
└─────────────────────────────────────┘
```

### Finger Status Legend:
- **T** = Thumb
- **I** = Index
- **M** = Middle
- **R** = Ring
- **P** = Pinky

- **✓** = Extended/Open
- **✗** = Folded/Closed

---

## Hand Type Detection

| Hand Type | Display | How it Works |
|-----------|---------|-------------|
| RIGHT | `[RIGHT]` | Detected when pinky is on the right side |
| LEFT | `[LEFT]` | Detected when pinky is on the left side |

---

## Tips for Better Detection

### ✅ DO:
- Hold gestures steady for 1-2 seconds
- Keep hand clearly visible in camera
- Ensure good lighting conditions
- Move hand slowly when changing gestures
- Keep fingers fully extended or fully folded

### ❌ DON'T:
- Make quick jerky movements
- Partially extend fingers (ambiguous)
- Block hand with other objects
- Keep hands in shadows
- Use extreme angles/rotations

---

## Gesture Confidence Scoring

| Confidence | Meaning | Reliability |
|------------|---------|------------|
| **99%** | Excellent detection | Very reliable |
| **95%** | Good detection | Reliable |
| **90%** | Fair detection | Acceptable |
| **85%** | Decent detection | Use with caution |
| **60%** | Poor detection | Low confidence |

---

## System Controls

| Key | Function |
|-----|----------|
| **Q** | Quit application |
| **D** | Toggle depth camera display |
| **3** | Toggle 3D information overlay |
| **H** | Toggle depth heatmap visualization |

---

## Troubleshooting

### Gesture Not Detected?
1. **Extend fingers more clearly** - Make sure fingers are fully extended
2. **Better lighting** - Ensure adequate lighting conditions
3. **Steady hand** - Keep hand still while showing gesture
4. **Hand closer to camera** - Move hand closer for better detection
5. **Try different angle** - MediaPipe works best with side/palm views

### Gesture Flickering (changing rapidly)?
- This is normal behavior when near gesture boundaries
- Hold gesture steadier to stabilize detection
- System has smoothing (gesture_history) to reduce flicker

### Confidence Too Low?
- Ensure fingers are clearly visible
- Make cleaner gestures (fully open or fully closed)
- Avoid partial finger extensions
- Improve lighting conditions

---

## Performance Indicators

**Current System Performance:**
- FPS: **11-12 frames/second**
- Response Time: **<100ms** per frame
- Max Hands Detected: **2 simultaneous**
- Gesture Recognition: **15+ patterns**

---

## Example Gesture Sequences

### Gesture 1: Greeting
```
Sequence: FIST → POINTING → PEACE → OPEN PALM
Meaning: "Hello, look, victory, welcome!"
```

### Gesture 2: Hand Signal
```
Sequence: FIST → THUMBS UP → ROCK
Meaning: "Good, I agree, awesome!"
```

### Gesture 3: Number Counting
```
Sequence: FIST → POINTING → PEACE → 3-FINGERS → FOUR
Meaning: "1, 2, 3, 4"
```

---

## Finger Pattern Recognition Format

If a gesture doesn't match a known pattern, it displays as:
```
GESTURE (T_I_M_R_P)
```

Where:
- **T** = Thumb extended (T) or folded (_)
- **I** = Index extended (I) or folded (_)
- **M** = Middle extended (M) or folded (_)
- **R** = Ring extended (R) or folded (_)
- **P** = Pinky extended (P) or folded (_)

### Examples:
- `T_IMR_` = Thumb extended, Index/Middle/Ring extended, Pinky folded
- `_I___P` = Only Index and Pinky extended (ROCK sign)
- `_____` = All folded (FIST)
- `TI MRP` = All extended (OPEN PALM)

---

## Color Coding

| Gesture Category | Color | RGB |
|------------------|-------|-----|
| Fist | Red | (0, 0, 255) |
| Thumbs Up | Orange | (0, 165, 255) |
| Pointing | Red | (255, 0, 0) |
| Peace | Cyan | (0, 255, 255) |
| Rock | Light Blue | (100, 100, 255) |
| Open Palm | Green | (0, 255, 0) |
| Multiple Fingers | Orange | (255, 127, 0) |
| Unknown | Gray | (128, 128, 128) |

---

## Advanced Features

### Depth Camera Integration
When depth camera is enabled:
- Shows hand distance from camera (in mm)
- Displays hand size (in pixels)
- Provides 3D hand orientation
- Better gesture context

### Dual Hand Detection
- Detect both left and right hands simultaneously
- Independent gesture recognition per hand
- Hand type automatically labeled
- Track multiple hand gestures

### Real-Time Emotion Integration
- Combines gesture recognition with facial emotion detection
- See both hand gesture + face emotion simultaneously
- Enhanced interaction analysis

---

## Gesture History

System maintains gesture history (last 3 frames) to:
- Reduce gesture flickering
- Filter noise
- Enable gesture timing analysis (in future)

---

**System Updated:** December 12, 2025  
**Status:** ✅ All 15+ gestures fully functional  
**Performance:** 11-12 FPS, Real-time detection
