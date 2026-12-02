"""
main.py
-------
Entry point for the Digital Behavior Analyzer.
Run this file to launch the application.
"""

from dashboard import Dashboard


def main():
    app = Dashboard()
    app.mainloop()


if __name__ == "__main__":
    main()
