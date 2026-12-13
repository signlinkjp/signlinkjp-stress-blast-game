"""Shared launcher for the D5 test suite.

The D4 suite assumed /usr/bin/chromium under xvfb. This package runs the same assertions on the
bundled Playwright Chromium in headless mode with ANGLE/SwiftShader, which is the software-GPU
configuration the benchmarks use. CHROMIUM overrides the browser binary, HEADFUL=1 runs a windowed
browser (xvfb-run -a) instead of headless.
"""
import os


def launch_kwargs(gpu=True, webgl=False):
    args = ['--no-sandbox', '--disable-gpu-sandbox']
    if gpu:
        args += ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader']
    if not webgl:
        args += ['--disable-webgl', '--disable-gpu']
    kwargs = {'headless': not os.environ.get('HEADFUL'), 'args': args}
    exe = os.environ.get('CHROMIUM')
    if exe:
        kwargs['executable_path'] = exe
    return kwargs
