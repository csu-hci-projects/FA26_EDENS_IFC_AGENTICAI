"""Run this file in PyCharm to open the selected-CVE prototype server."""
from backend.server import serve

if __name__ == '__main__':
    serve(research=True, materials='selected')
