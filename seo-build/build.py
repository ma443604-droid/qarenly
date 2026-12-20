# -*- coding: utf-8 -*-
"""أمر واحد: يولّد نصوص الموبايلات (texts.json) وكل صفحات SEO من index.html.

    python3 seo-build/build.py

- build-texts.py: بيقرأ DATA من index.html ويولّد seo-build/texts.json من نفس الأرقام،
  فالنصوص بتتحدّث أوتوماتيك مع أي تغيير في الأسعار.
- build3.py: يولّد الصفحات ويحط نص كل موديل في كارت «عن {الموديل} بالأرقام».
"""
import os, runpy
here = os.path.dirname(os.path.abspath(__file__))
runpy.run_path(os.path.join(here, 'build-texts.py'), run_name='__main__')
runpy.run_path(os.path.join(here, 'build3.py'), run_name='__main__')
