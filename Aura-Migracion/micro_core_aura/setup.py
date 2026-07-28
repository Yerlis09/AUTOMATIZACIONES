from setuptools import setup, find_packages

setup(
    name="microservice-aura-config",
    version="0.1.0",
    packages=find_packages(exclude=["manage.py", "*.yaml", "requirements.local.txt"]),
    include_package_data=True,
    install_requires=[
        "cryptography>=44.0.3",
        "Django>=5.2.1",
        "django-cors-headers>=4.7.0",
        "django-environ>=0.12.0",
        "django-filter>=25.1",
        "djangorestframework>=3.16.0",
        "djangorestframework_simplejwt>=5.5.0",
        "psycopg2-binary>=2.9.10",
    ],
    entry_points={
        "console_scripts": [],
    },
    classifiers=[
        "Framework :: Django",
        "Lenguaje :: Python :: 3",
    ],
    python_requires=">=3.10",
)
