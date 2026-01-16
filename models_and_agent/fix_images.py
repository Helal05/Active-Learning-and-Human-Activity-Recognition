import glob
import shutil
import os

# Find all images in subdirectories
all_images = glob.glob('5_tr20/**/*.jpg', recursive=True)
print(f"Found {len(all_images)} images total")

# Move them to the root 5_tr20 folder
moved = 0
for img_path in all_images:
    if '5_tr20\\5_tr20\\' in img_path or '5_tr20/5_tr20/' in img_path:
        filename = os.path.basename(img_path)
        dest = os.path.join('5_tr20', filename)
        if not os.path.exists(dest):
            shutil.copy(img_path, dest)
            moved += 1
            print(f"Copied {filename}")

print(f"\nMoved {moved} images to 5_tr20/")
print(f"Files in 5_tr20/: {len(glob.glob('5_tr20/*.jpg'))}")
