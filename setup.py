from setuptools import setup, find_packages

setup(
    name='pyterm',
    version='0.1.0',
    description='A web-based terminal and system monitor with natural language command support.',
    author='Your Name',
    packages=find_packages(),
    include_package_data=True,
    install_requires=[
        # Add your dependencies here or use requirements.txt
    ],
    entry_points={
        'console_scripts': [
            'pyterm = interfaces.web_app:main',
        ],
    },
    python_requires='>=3.7',
)
