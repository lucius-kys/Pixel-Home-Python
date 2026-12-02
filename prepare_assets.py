"""One-time helper that prepares the supplied artwork for Pixel Home.

Run this after replacing the source images or GIFs:
    python prepare_assets.py

It crops white margins, removes only white areas connected to the crop edge,
and saves transparent PNGs. The game itself then loads those PNGs quickly.
This uses Pygame only; no Pillow install is needed.
"""
import os

import pygame

pygame.init()

ROOT = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.join(ROOT, "assets")
SOURCE = os.path.join(ASSETS, "source")
OUTPUT = os.path.join(ASSETS, "prepared")


def remove_connected_white(image):
    """Make near-white pixels transparent if they connect to the image edge."""
    width, height = image.get_size()
    rgb = pygame.image.tostring(image, "RGB")
    background = bytearray(width*height)
    stack = []

    def add_white_pixel(index):
        if background[index]:
            return
        offset = index*3
        red, green, blue = rgb[offset], rgb[offset+1], rgb[offset+2]
        if min(red,green,blue)>=232 and max(red,green,blue)-min(red,green,blue)<=24:
            background[index]=1
            stack.append(index)

    for x in range(width):
        add_white_pixel(x)
        add_white_pixel((height-1)*width+x)
    for y in range(height):
        add_white_pixel(y*width)
        add_white_pixel(y*width+width-1)

    while stack:
        index=stack.pop()
        x,y=index%width,index//width
        if x>0: add_white_pixel(index-1)
        if x+1<width: add_white_pixel(index+1)
        if y>0: add_white_pixel(index-width)
        if y+1<height: add_white_pixel(index+width)

    rgba=bytearray(width*height*4)
    for index in range(width*height):
        source=index*3
        target=index*4
        rgba[target:target+3]=rgb[source:source+3]
        rgba[target+3]=0 if background[index] else 255
    result=pygame.image.frombytes(bytes(rgba),(width,height),"RGBA")
    bounds=result.get_bounding_rect()
    return result.subsurface(bounds).copy()


def save_cutout(source_path, crop_box, output_path):
    """Crop one white-backed character, remove its backdrop, and save a PNG."""
    original=pygame.image.load(source_path)
    cropped=original.subsurface(pygame.Rect(crop_box)).copy()
    pygame.image.save(remove_connected_white(cropped),output_path)


def main():
    os.makedirs(OUTPUT,exist_ok=True)

    # The character JPGs are square canvases with large white margins.
    save_cutout(os.path.join(SOURCE,"naruto.jpg"),(190,150,330,440),
                os.path.join(OUTPUT,"naruto.png"))
    save_cutout(os.path.join(SOURCE,"hinata.jpg"),(135,105,205,260),
                os.path.join(OUTPUT,"hinata.png"))

    # Keep the supplied animated running ninja's transparent animation frames.
    run_folder=os.path.join(ASSETS,"running_frames")
    for index in range(6):
        frame=pygame.image.load(os.path.join(run_folder,f"run_{index:02d}.png"))
        bounds=frame.get_bounding_rect()
        pygame.image.save(frame.subsurface(bounds).copy(),
                          os.path.join(OUTPUT,f"run_{index:02d}.png"))

    # The sticker GIF has a white page around it, so cut out each animation frame.
    anime_folder=os.path.join(ASSETS,"anime_frames")
    for index in range(11):
        frame=pygame.image.load(os.path.join(anime_folder,f"anime_{index:02d}.png"))
        crop=frame.subsurface(pygame.Rect(125,0,235,498)).copy()
        pygame.image.save(remove_connected_white(crop),
                          os.path.join(OUTPUT,f"guard_{index:02d}.png"))

    print("Prepared 2 portraits, 6 running frames, and 11 guard frames in assets/prepared/")
    pygame.quit()


if __name__=="__main__":
    main()
