"""
Constants and mappings for Dart Documentation Builder.
"""

URL_MAP = {
    "site.dart-api": "https://api.dart.dev",
    "site.repo.dart.sdk": "https://github.com/dart-lang/sdk",
    "site.pub-pkg": "https://pub.dev/packages",
    "site.pub": "https://pub.dev",
    "site.repo.dart.org": "https://github.com/dart-lang",
    "site.flutter-docs": "https://docs.flutter.dev",
    "site.pub-api": "https://pub.dev/api",
    "site.flutter-blog": "https://medium.com/flutter",
    "site.flutter": "https://flutter.dev",
    "site.repo.dart.samples": "https://github.com/dart-lang/samples",
    "site.repo.this": "https://github.com/dart-lang/site-www",
    "site.repo.dart.lang": "https://github.com/dart-lang/language",
    "site.dartpad": "https://dartpad.dev",
    "site.yt.watch": "https://www.youtube.com/watch?v=",
    "site.news": "https://news.dart.dev",
    "site.announce": "https://groups.google.com/a/dartlang.org/g/announce",
    "site.jaspr": "https://jaspr.site/",
    "site.yt.playlist": "https://www.youtube.com/playlist?list=",
    "site.flutter-api": "https://api.flutter.dev",
    "site.apple-dev": "https://developer.apple.com",
    "site.android-dev": "https://developer.android.com",
    "pub": "https://pub.dev",
    "site.redirect.go": "https://go.dev",
}

STATUS_MAP = {
    "experimental": "**[Experimental]**",
    "deprecated": "**[Deprecated]**",
    "removed": "**[Removed]**",
    "versioned": "**[Versioned]**",
}

NON_EMOJI_UNICODE_MAP = {
    "y": "✓",
    "yes": "✓",
    "no": "✗",
    "na": "N/A",
}

METADATA_DEFAULTS = {
    "book.title": "Dart Documentation",
    "book.link": "https://dart.dev",
    "channel": "stable",
    "version": "3.x",
    "version.link": "https://dart.dev",
    "version.cycle": "3",
    "version.codename": "Dart 3",
}

DEFAULT_SECTIONS = [
    "overview.md",
    "get-dart",
    "language",
    "libraries",
    "effective-dart",
    "null-safety",
    "interop",
    "tools",
    "server",
    "web",
    "community",
    "resources",
]
