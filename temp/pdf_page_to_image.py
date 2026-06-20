import glb
import os
import fitz

source = 'trice01.pdf'
source_path = os.path.join(glb.sources_dir, source)
doc = fitz.open(source_path)
page_index = 300
zoom = 2
matrix = fitz.Matrix(zoom, zoom)
page = doc.load_page(page_index)
pix = page.get_pixmap(matrix=matrix, colorspace=fitz.csGRAY)
image_filename = "{}-{}.png".format(source, page_index)
image_path = os.path.join(glb.temp1_dir, image_filename)
pix.save(image_path)