import cv2
import numpy as np
import time

# --- MOCK AI COMPONENTS START ---

def segment_hair(frame, scale=1.0):
    """
    [MOCK FUNCTION]
    In a real PyTorch application, this function would:
    1. Pre-process the frame (resize, normalize).
    2. Run the frame through a pre-trained Deep Neural Network (e.g., U-Net or DeepLabV3 MobileNet).
    3. The model outputs a probability mask (tensor) where each pixel represents the chance it is 'hair'.
    4. Post-process the mask (thresholding, resizing back to original size).

    Here, we simulate segmentation by creating a simple elliptical mask in the upper center
    of the image, roughly where a head would be, for demonstration purposes.
    
    Args:
        frame: Input video frame.
        scale: Downscale factor (0.0 < scale <= 1.0) for performance tuning.
    """
    H, W, _ = frame.shape
    
    # Optionally downscale for faster processing
    if 0 < scale < 1.0:
        small_h, small_w = int(H * scale), int(W * scale)
        working_h, working_w = small_h, small_w
    else:
        working_h, working_w = H, W
    
    # Create an empty mask
    mask = np.zeros((working_h, working_w), dtype=np.uint8)
    
    # Define parameters for an ellipse (simulating a head/hair region)
    center_x, center_y = working_w // 2, working_h // 3
    axis_x, axis_y = working_w // 5, working_h // 4
    
    # Draw a filled white ellipse on the mask
    cv2.ellipse(mask, (center_x, center_y), (axis_x, axis_y), 0, 0, 360, 255, -1)
    
    # Simple smoothing to make the edge less harsh
    mask = cv2.GaussianBlur(mask, (5, 5), 0)
    
    # Resize back to original if downscaled
    if 0 < scale < 1.0:
        mask = cv2.resize(mask, (W, H), interpolation=cv2.INTER_LINEAR)
    
    # Normalize mask to 0.0 to 1.0 (float32) for blending
    mask = mask.astype(np.float32) / 255.0
    
    return mask

def apply_new_style(frame, hair_mask, style_type="long_wavy_red", blend_strength=0.6):
    """
    [MOCK FUNCTION]
    In a real application, this function would:
    1. Use the hair_mask to isolate the target area.
    2. Utilize a Generative AI model (like a GAN or Diffusion Model) trained on hair
       to synthesize the new style (e.g., 'long_wavy_red') onto the isolated area,
       while respecting the face contour and lighting conditions.
    3. Output the final generated hair image.

    Here, we simply apply a new color filter to the mocked hair area.
    
    Args:
        frame: Input video frame (uint8 BGR).
        hair_mask: Hair region mask (float32, [0.0, 1.0]).
        style_type: String identifier for the hairstyle color.
        blend_strength: How much original frame to blend back (0.0 to 1.0).
    """
    # Map styles to BGR colors
    style_colors = {
        "long_wavy_red": (0, 0, 255),
        "short_blonde": (0, 200, 255),
        "natural_brown": (42, 42, 165),
        "jet_black": (0, 0, 0),
        "fun_green": (0, 255, 0),
        "purple_fantasy": (200, 0, 150)
    }
    
    # Get color for this style (fallback to red if unknown)
    style_color = style_colors.get(style_type, (0, 0, 255))
    
    # Create a color layer (uint8)
    color_overlay = np.full_like(frame, style_color, dtype=np.uint8)
    
    # Ensure mask has three dimensions for broadcasting (H, W, 1), float32 in [0.0, 1.0]
    hair_mask_3d = np.expand_dims(hair_mask.astype(np.float32), axis=2)
    
    # Convert frame to float32 for safe arithmetic
    frame_f = frame.astype(np.float32)
    color_f = color_overlay.astype(np.float32)
    
    # Blend: preserve non-hair area, apply style to hair area
    # output = frame * (1 - mask) + color * mask
    output_f = frame_f * (1.0 - hair_mask_3d) + color_f * hair_mask_3d
    
    # Optionally blend some original frame back for a softer, more natural look
    blend_strength = np.clip(blend_strength, 0.0, 1.0)
    final_f = frame_f * (1.0 - blend_strength * hair_mask_3d) + output_f * (blend_strength * hair_mask_3d)
    
    # Clip to valid range and convert back to uint8
    result = np.clip(final_f, 0, 255).astype(np.uint8)
    
    return result

# --- MOCK AI COMPONENTS END ---

def main():
    # 1. Initialize Video Capture
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open webcam.")
        return

    # Available hairstyles
    styles = ["long_wavy_red", "short_blonde", "natural_brown", "jet_black", "fun_green", "purple_fantasy"]
    style_index = 0
    
    # Configuration
    processing_scale = 1.0  # 0.6-0.8 for faster processing, 1.0 for full resolution
    blend_strength = 0.6    # 0.0 to 1.0; higher = more original frame blended in
    show_fps = True
    show_controls = True
    
    print(f"Starting virtual try-on")
    print(f"Available styles: {', '.join(styles)}")
    print(f"\nControls:")
    print(f"  'n' / 'p'  : next/previous style")
    print(f"  'f'        : toggle FPS display")
    print(f"  'h'        : toggle controls help")
    print(f"  '+' / '-'  : increase/decrease blend strength")
    print(f"  'q' / ESC  : quit")
    
    # Variables for FPS calculation
    frame_count = 0
    start_time = time.time()
    
    while True:
        # 2. Read Frame
        ret, frame = cap.read()
        if not ret:
            print("Error: Failed to capture frame.")
            break
        
        # Mirror the frame for a more natural selfie experience
        frame = cv2.flip(frame, 1)

        # 3. Real-Time Processing Pipeline
        try:
            # Step A: Segmentation (Deep Learning) with optional downscaling
            hair_mask = segment_hair(frame, scale=processing_scale)
            
            # Step B: Apply New Style (Generative AI)
            current_style_name = styles[style_index]
            processed_frame = apply_new_style(frame, hair_mask, current_style_name, blend_strength=blend_strength)

        except Exception as e:
            # Fallback if processing fails (e.g., bad model inference)
            print(f"Processing error: {e}. Displaying raw frame.")
            processed_frame = frame.copy()
        
        # Calculate FPS
        frame_count += 1
        elapsed_time = time.time() - start_time
        fps = frame_count / elapsed_time if elapsed_time > 0 else 0

        # Display status text
        y_offset = 30
        cv2.putText(processed_frame, f"Style: {current_style_name.replace('_', ' ').title()}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
        y_offset += 30
        
        if show_fps:
            cv2.putText(processed_frame, f"FPS: {fps:.2f}", (10, y_offset), 
                        cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            y_offset += 30
        
        cv2.putText(processed_frame, f"Blend: {blend_strength:.2f}", (10, y_offset), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.65, (200, 255, 200), 1)
        
        cv2.putText(processed_frame, "[AI Components MOCKED]", (10, processed_frame.shape[0] - 10), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 255), 1)
        
        if show_controls:
            help_text = "n/p: style  f: FPS  h: help  +/-: blend  q: quit"
            cv2.putText(processed_frame, help_text, (10, processed_frame.shape[0] - 30),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.45, (200, 200, 200), 1)

        # 4. Display Frame
        cv2.imshow('Real-Time Virtual Hairstyle Try-On', processed_frame)

        # 5. Handle keyboard input
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q') or key == 27:  # 'q' or ESC
            break
        elif key == ord('n'):
            style_index = (style_index + 1) % len(styles)
            print(f"Style changed to: {styles[style_index].replace('_', ' ').title()}")
        elif key == ord('p'):
            style_index = (style_index - 1) % len(styles)
            print(f"Style changed to: {styles[style_index].replace('_', ' ').title()}")
        elif key == ord('f'):
            show_fps = not show_fps
        elif key == ord('h'):
            show_controls = not show_controls
        elif key == ord('+') or key == ord('='):
            blend_strength = min(1.0, blend_strength + 0.1)
            print(f"Blend strength: {blend_strength:.2f}")
        elif key == ord('-') or key == ord('_'):
            blend_strength = max(0.0, blend_strength - 0.1)
            print(f"Blend strength: {blend_strength:.2f}")

    # 6. Cleanup
    cap.release()
    cv2.destroyAllWindows()
    print("Application closed.")

if __name__ == "__main__":
    main()