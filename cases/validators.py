from PIL import Image, ImageFilter, ImageStat

MIN_SIDE = 256          # smallest allowed width/height in pixels
MIN_SHARPNESS = 15      # lower = more blurry
MIN_BRIGHTNESS = 15     # mean pixel value, almost black below this
MAX_BRIGHTNESS = 240    # almost white above this
MIN_CONTRAST = 10       # standard deviation of pixel values

LAPLACIAN = ImageFilter.Kernel((3, 3), (0, 1, 0, 1, -4, 1, 0, 1, 0), scale=1, offset=128)


def check_xray_quality(file):
    """Return a list of problems. An empty list means the image is suitable."""
    problems = []
    img = Image.open(file)
    width, height = img.size

    if min(width, height) < MIN_SIDE:
        problems.append(
            f"The image is too small ({width}x{height}px). It must be at least {MIN_SIDE}px on each side."
        )

    gray = img.convert("L")
    gray.thumbnail((1024, 1024))

    stat = ImageStat.Stat(gray)
    mean, stddev = stat.mean[0], stat.stddev[0]

    if mean < MIN_BRIGHTNESS:
        problems.append("The image is too dark.")
    elif mean > MAX_BRIGHTNESS:
        problems.append("The image is too bright or washed out.")
    elif stddev < MIN_CONTRAST:
        problems.append("The image has too little contrast to be analysed.")

    sharpness = ImageStat.Stat(gray.filter(LAPLACIAN)).var[0]
    if sharpness < MIN_SHARPNESS:
        problems.append("The image looks blurry.")

    file.seek(0)
    return problems