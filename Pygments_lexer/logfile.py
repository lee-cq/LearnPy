#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : logfile
@Author     : LeeCQ
@Date-Time  : 2021/7/3 1:18

日志文件的语法高亮

"""
from pygments import highlight

from pygments.formatters import HtmlFormatter

from pygments.lexer import RegexLexer
from pygments.style import Style
from pygments.token import *

log = Token

log.constant = Token
log.date = Token.log.date
log.debug = Token.log.debug
log.error = Token.log.error
log.exception = Token.log.exception
log.exceptiontype = Token.log.exceptiontype
log.info = Token.log.info
log.string = Token.log.string
log.verbose = Token.log.verbose
log.warning = Token.log.warning

array = [
    {
        "match": "\\b(Trace)\\b:",
        "name": "comment log.verbose"
    },
    {
        "match": "(?i)\\[(verbose|verb|vrb|vb|v)\\]",
        "name": "comment log.verbose"
    },
    {
        "match": "(?<=^[\\s\\d\\p]*)\\bV\\b",
        "name": "comment log.verbose"
    },
    {
        "match": "\\b(DEBUG|Debug)\\b|(?i)\\b(debug)\\:",
        "name": "markup.changed log.debug"
    },
    {
        "match": "(?i)\\[(debug|dbug|dbg|de|d)\\]",
        "name": "markup.changed log.debug"
    },
    {
        "match": "(?<=^[\\s\\d\\p]*)\\bD\\b",
        "name": "markup.changed log.debug"
    },
    {
        "match": "\\b(HINT|INFO|INFORMATION|Info|NOTICE|II)\\b|(?i)\\b(info|information)\\:",
        "name": "markup.inserted log.info"
    },
    {
        "match": "(?i)\\[(information|info|inf|in|i)\\]",
        "name": "markup.inserted log.info"
    },
    {
        "match": "(?<=^[\\s\\d\\p]*)\\bI\\b",
        "name": "markup.inserted log.info"
    },
    {
        "match": "\\b(WARNING|WARN|Warn|WW)\\b|(?i)\\b(warning)\\:",
        "name": "markup.deleted log.warning"
    },
    {
        "match": "(?i)\\[(warning|warn|wrn|wn|w)\\]",
        "name": "markup.deleted log.warning"
    },
    {
        "match": "(?<=^[\\s\\d\\p]*)\\bW\\b",
        "name": "markup.deleted log.warning"
    },
    {
        "match": "\\b(ALERT|CRITICAL|EMERGENCY|ERROR|FAILURE|FAIL|Fatal|FATAL|Error|EE)\\b|(?i)\\b(error)\\:",
        "name": "string.regexp, strong log.error"
    },
    {
        "match": "(?i)\\[(error|eror|err|er|e|fatal|fatl|ftl|fa|f)\\]",
        "name": "string.regexp, strong log.error"
    },
    {
        "match": "(?<=^[\\s\\d\\p]*)\\bE\\b",
        "name": "string.regexp, strong log.error"
    },
    {
        "match": "\\b\\d{4}-\\d{2}-\\d{2}(T|\\b)",
        "name": "comment log.date"
    },
    {
        "match": "(?<=(^|\\s))\\d{2}[^\\w\\s]\\d{2}[^\\w\\s]\\d{4}\\b",
        "name": "comment log.date"
    },
    {
        "match": "\\d{1,2}:\\d{2}(:\\d{2}([.,]\\d{1,})?)?(Z| ?[+-]\\d{1,2}:\\d{2})?\\b",
        "name": "comment log.date"
    },
    {
        "match": "\\b([0-9a-fA-F]{40}|[0-9a-fA-F]{10}|[0-9a-fA-F]{7})\\b",
        "name": "constant.language"
    },
    {
        "match": "\\b[0-9a-fA-F]{8}[-]?([0-9a-fA-F]{4}[-]?){3}[0-9a-fA-F]{12}\\b",
        "name": "constant.language log.constant"
    },
    {
        "match": "\\b([0-9a-fA-F]{2,}[:-])+[0-9a-fA-F]{2,}+\\b",
        "name": "constant.language log.constant"
    },
    {
        "match": "\\b([0-9]+|true|false|null)\\b",
        "name": "constant.language log.constant"
    },
    {
        "match": "\"[^\"]*\"",
        "name": "string log.string"
    },
    {
        "match": "(?<![\\w])'[^']*'",
        "name": "string log.string"
    },
    {
        "match": "\\b([a-zA-Z.]*Exception)\\b",
        "name": "string.regexp, emphasis log.exceptiontype"
    },
    {
        "begin": "^[\\t ]*at",
        "end": "$",
        "match": "^[\\t ]*at.*$",
        "name": "string.key, emphasis log.exception"
    },
    {
        "match": "\\b[a-z]+://\\S+\\b/?",
        "name": "constant.language log.constant"
    },
    {
        "match": "(?<![\\w/\\\\])([\\w-]+\\.)+([\\w-])+(?![\\w/\\\\])",
        "name": "constant.language log.constant"
    }
]


class VscodeDorkStyle(Style):
    """VSCode黑色风格 """
    default_style = ""
    styles = {
        log.constant: '#569cd6',
        log.date: '#6A9955',
        log.string: '#ce9178',

        log.verbose: '#6A9955',
        log.debug: '#569cd6',
        log.info: '#b5cea8',
        log.warning: '#f4ad42',
        log.error: '#af1f1f bold',
        log.exception: 'italic #d16969 ',
        log.exceptiontype: '#d16969 bold',

    }


class LogLexer(RegexLexer):
    """日志语法分析器"""
    name = 'Log'
    aliases = ['log']
    filenames = ['*.log', '*.log*']

    tokens = {
        'root': [
            (r'\b(Trace)\b:', log.verbose),
            (r'(?i)\[(verbose|verb|vrb|vb|v)\]', log.verbose),
            (r'(?<=^[\s\d\p]*)\bV\b', log.verbose),
            (r'\b(DEBUG|Debug)\b|(?i)\b(debug)\:', log.debug),
            (r'(?i)\[(debug|dbug|dbg|de|d)\]', log.debug),
            (r'(?<=^[\s\d\p]*)\bD\b', log.debug),
            (r'\b(HINT|INFO|INFORMATION|Info|NOTICE|II)\b|(?i)\b(info|information)\:', log.info),
            (r'(?i)\[(information|info|inf|in|i)\]', log.info),
            (r'(?<=^[\s\d\p]*)\bI\b', log.info),
            (r'\b(WARNING|WARN|Warn|WW)\b|(?i)\b(warning)\:', log.warning),
            (r'(?i)\[(warning|warn|wrn|wn|w)\]', log.warning),
            (r'(?<=^[\s\d\p]*)\bW\b', log.warning),
            (r'\b(ALERT|CRITICAL|EMERGENCY|ERROR|FAILURE|FAIL|Fatal|FATAL|Error|EE)\b|(?i)\b(error)\:', log.error),
            (r'(?i)\[(error|eror|err|er|e|fatal|fatl|ftl|fa|f)\]', log.error),
            (r'(?<=^[\s\d\p]*)\bE\b', log.error),
            (r'\b\d{4}-\d{2}-\d{2}(T|\b)', log.date),
            (r'(?<=(^|\s))\d{2}[^\w\s]\d{2}[^\w\s]\d{4}\b', log.date),
            (r'\d{1,2}:\d{2}(:\d{2}([.,]\d{1,})?)?(Z| ?[+-]\d{1,2}:\d{2})?\b', log.date),
            (r'\b([0-9a-fA-F]{40}|[0-9a-fA-F]{10}|[0-9a-fA-F]{7})\b', log.language),
            (r'\b[0-9a-fA-F]{8}[-]?([0-9a-fA-F]{4}[-]?){3}[0-9a-fA-F]{12}\b', log.language),
            (r'\b([0-9a-fA-F]{2,}[:-])+[0-9a-fA-F]{2,}+\b', log.constant),
            (r'\b([0-9]+|true|false|null)\b', 'constant.language log.constant'),
            (r'"[^"]*"', log.string),
            (r"(?<![\w])'[^']*'", log.string),
            (r'\b([a-zA-Z.]*Exception)\b', log.exceptiontype),
            (r'^[\t ]*at.*$', log.exception),
            (r'\b[a-z]+://\S+\b/?', log.constant),
            (r'(?<![\w/\\])([\w-]+\.)+([\w-])+(?![\w/\\])', log.constant)
        ]
    }


a = highlight(open('./test_log.log', 'r', encoding='utf8').read(), LogLexer(), HtmlFormatter())
print(a)
