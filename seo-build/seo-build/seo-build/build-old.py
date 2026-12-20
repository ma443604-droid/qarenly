# -*- coding: utf-8 -*-
"""أمر واحد: يولّد كل صفحات SEO من index.html (بدون أي مكتبات خارجية).

    python3 seo-build/build.py
"""
import os, runpy
here = os.path.dirname(os.path.abspath(__file__))
runpy.run_path(os.path.join(here, 'build3.py'), run_name='__main__')
