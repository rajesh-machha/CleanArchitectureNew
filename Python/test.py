from moviepy.config import change_settings
change_settings({"IMAGEMAGICK_BINARY": r"C:\\Program Files\\ImageMagick-7.1.2-Q16-HDRI\\magick.exe"})

from moviepy.editor import TextClip

clip = TextClip("MoviePy is working!", fontsize=70, color='white', size=(640, 480))
clip = clip.set_duration(5)

clip.write_videofile("test_output.mp4", fps=24)