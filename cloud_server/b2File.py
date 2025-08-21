#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : b2File.py
@Author     : LeeCQ
@Date-Time  : 2020/1/9 12:37

b2云存储相关的api测试

{
  "files": [
    {
      "accountId": "54cf619a12f6",
      "action": "upload",
      "bucketId": "35142caf363179ea61e20f16",
      "contentLength": 110768,
      "contentSha1": "e5a48a6f06684bf2559f932c6977ba17ea6a303e",
      "contentType": "image/jpeg",
      "fileId": "4_z35142caf363179ea61e20f16_f1140506a121f5f82_d20191118_m111006_c000_v0001053_t0044",
      "fileInfo": {
        "src_last_modified_millis": "1574004038514"
      },
      "fileName": "20180305_4315595577806821715.jpg",
      "uploadTimestamp": 1574075406000
    },
    {
      "accountId": "54cf619a12f6",
      "action": "upload",
      "bucketId": "35142caf363179ea61e20f16",
      "contentLength": 115942987,
      "contentSha1": "cc09526b485f2639c2ffd71b801e4c21bbccb084",
      "contentType": "audio/mp3",
      "fileId": "4_z35142caf363179ea61e20f16_f10544e3e0ecf74d7_d20200108_m123114_c000_v0001035_t0056",
      "fileInfo": {
        "src_last_modified_millis": "1578116505969"
      },
      "fileName": "\u7cbe\u76ca\u521b\u4e1a.mp3",
      "uploadTimestamp": 1578486674000
    }
  ],
  "nextFileName": null
}

====================================================================

"""
import subprocess, json, io, os

from b2sdk.account_info.abstract import AbstractAccountInfo
from b2sdk.account_info.upload_url_pool import UrlPoolAccountInfo
from b2sdk.api import B2Api
# from b2sdk.raw_api import B2RawApi


class B2CLI(object):
    """通过B2的命令行工具制作的SDK工具 -- 多数的方法尾经测试。

    b2 --help <<<
    This program provides command-line access to the B2 service.
    这个程序提供了访问B2服务的命令行工具。

Usages:

    b2 authorize-account [<applicationKeyId>] [<applicationKey>]
            通过KeyID和Key获取授权信息
    b2 cancel-all-unfinished-large-files <bucketName>
            清除全部的未完成的大文件
    b2 cancel-large-file <fileId>
            清除大文件  <文件的id>
    b2 clear-account
            清除账户授权
    b2 copy-file-by-id [--metadataDirective [copy|replace]] [--contentType <contentType>] \
             [--info <key>=<value>]* [--range start,end] \
             <sourceFileId> <destinationBucketName> <b2FileName>
             通过fileId复制文件
        ->>> --help
                    复制一个文件版本到指定的桶(服务器端，*不是*通过下载+上传)。
                    将源B2文件的内容复制到目标桶中 并将给定的名称分配给新的B2文件。
    b2 create-bucket [--bucketInfo <json>] [--corsRules <json>] [--lifecycleRules <json>] <bucketName> [allPublic | allPrivate]
            创建一个新的桶
    b2 create-key [--duration <validDurationSeconds>] [--bucket <bucketName>] [--namePrefix <namePrefix>] <keyName> <capabilities>
            创建一个新的密匙
    b2 delete-bucket <bucketName>
            删除一个桶
    b2 delete-file-version [<fileName>] <fileId>
            删除一个文件版本
    b2 delete-key <applicationKeyId>
            删除一个密匙
    b2 download-file-by-id [--noProgress] <fileId> <localFileName>
            通过B2的文件ID下载一个文件 需要制定本地文件名
    b2 download-file-by-name [--noProgress] <bucketName> <fileName> <localFileName>
            通过B2储存的文件名下载一个文件 -- 指定本地文件名
    b2 get-account-info
            获取账户的授权信息
    b2 get-bucket [--showSize] <bucketName>
            取得一个桶info  - JSON
    b2 get-download-auth [--prefix <fileNamePrefix>] [--duration <durationInSeconds>] <bucketName>
            获取下载令牌
    b2 get-download-url-with-auth [--duration <durationInSeconds>] <bucketName> <fileName>
            获取一个有账户令牌的下载链接
    b2 get-file-info <fileId>
            获取文件信息 通过文件的ID
    b2 help [commandName]
            获取帮助信息
    b2 hide-file <bucketName> <fileName>
            隐藏文件
    b2 list-buckets
            返回桶列表
    b2 list-file-names <bucketName> [<startFileName>] [<maxToShow>]
            返回一个桶的文件列表 -- JSON
    b2 list-file-versions <bucketName> [<startFileName>] [<startFileId>] [<maxToShow>]
            返回一个文件的迭代版本
    b2 list-keys
            返回已生成的Key列表
    b2 list-parts <largeFileId>
            返回大文件的切片列表 - FileId
    b2 list-unfinished-large-files <bucketName>
            返回未完成的大文件列表
    b2 ls [--long] [--versions] [--recursive] <bucketName> [<folderName>]
            返回桶的文件列表 - 类似Linux ls
    b2 make-url <fileId>
            获取一个文件的下载URL
    b2 sync [--delete] [--keepDays N] [--skipNewer] [--replaceNewer] \
        [--compareVersions <option>] [--compareThreshold N] \
        [--threads N] [--noProgress] [--dryRun ] [--allowEmptySource ] \
        [--excludeRegex <regex> [--includeRegex <regex>]] \
        [--excludeDirRegex <regex>] \
        [--excludeAllSymlinks ] \
        <source> <destination>
            同步文件选项
        --->>> help:

    b2 update-bucket [--bucketInfo <json>] [--corsRules <json>] [--lifecycleRules <json>] <bucketName> [allPublic | allPrivate]
            更新桶信息
    b2 upload-file [--sha1 <sha1sum>] [--contentType <contentType>] \
        [--info <key>=<value>]* [--minPartSize N] \
        [--noProgress] [--threads N] <bucketName> <localFilePath> <b2FileName>
            上传文件
    b2 version
            版本信息

The environment variable B2_ACCOUNT_INFO specifies the sqlite
file to use for caching authentication information.
环境变量B2_ACCOUNT_INFO指定用于缓存账户授权信息的SQLite文件
The default file to use is: ~/.b2_account_info

For more details on one command: b2 help <command>

When authorizing with application keys, this tool requires that the key
have the 'listBuckets' capability so that it can take the bucket names
you provide on the command line and translate them into bucket IDs for the
B2 Storage service.  Each different command may required additional
capabilities.  You can find the details for each command in the help for
that command.
    """

    def __init__(self, key_id=None, application_key=None):
        self.keyId, self.Key = key_id, application_key
        if key_id:
            self.login(key_id, application_key)

        self.auth_info = None
        self.auth_download = None

    # def __del__(self):
    #     self.clear_account()

    def clear_account(self):
        return self.__cli('b2 clear-account')

    @staticmethod
    def __cli(cmd, encoding='utf8'):
        _res = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, bufsize=-1)
        return io.TextIOWrapper(_res.stdout, encoding=encoding).read()

    @staticmethod
    def __cli_os(cmd):
        _res = os.popen(cmd)
        return _res.read()

    # 登录
    def login(self, key_id, application_key):
        print('Login ...')
        self.keyId, self.Key = key_id, application_key
        return self.__cli(f'b2 authorize-account {key_id} {application_key}')

    # 登出
    def logout(self):
        return self.__cli('b2 clear-account')

    def get_auth_info(self):
        """获取已登录的账户的账户信息

        :return:   {'accountAuthToken'
                    'accountId'
                    'allowed': {'bucketId'
                                'bucketName'
                                'capabilities'
                                }
                    'namePrefix':
                    'apiUrl'
                    'applicationKey'
                    'downloadUrl'
                    }
        """
        __a = json.loads(self.__cli('b2 get-account-info'))
        self.auth_info = __a
        return __a

    # 获取桶的详细信息
    def get_bucket_info(self, bucket_name):
        """b2 get-bucket --showSize

        :return:
        """
        return json.loads(self.__cli(f'b2 get-bucket --showSize {bucket_name}'))

    # 获取一个私有的桶的授权令牌
    def get_download_auth(self, bucket_name, prefix=None, duration=86400) -> str:
        """获取私有桶的下载授权信息

        b2 get-download-auth [--prefix <fileNamePrefix>] [--duration <durationInSeconds>] <bucketName>
        :return
        """
        _ = 'b2 get-download-auth '
        if prefix:
            _ += f'--prefix {prefix} '
        __r = self.__cli(_ + f'--duration {duration} {bucket_name}')
        self.auth_download = __r
        return __r

    # 获取一个包含授权令牌的下载链接
    def get_download_url_with_auth(self, bucket_name, file_name, duration=86400):
        """获取一个包含授权令牌的下载链接

        b2 get-download-url-with-auth [--duration <durationInSeconds>] <bucketName> <fileName>
        :return: URL
        """
        return self.__cli(f'b2 get-download-url-with-auth --duration {duration} {bucket_name} {file_name}')

    # 获取一个文件的详细信息
    def get_file_info(self, file_id) -> json:
        """获取一个文件的详细信息

        b2 get-file-info <fileId>
        """
        return json.loads(self.__cli(f'b2 get-file-info {file_id}'))

    # 列出文件列表 类似于Linux的ls命令。
    def ls(self, bucket_name, long=False, recursive=False, folder_name=''):
        """b2 ls [--long] [--versions] [--recursive] <bucketName> [<folderName>]

        :param bucket_name:
        :param long:
        :param recursive:
        :param folder_name:
        :return:
        """
        _c = 'b2 ls '
        _c += '--long ' if long else ' '
        _c += '--recursive ' if recursive else ' '
        _c += f'{bucket_name}  {folder_name}'
        _r = self.__cli(_c)
        _r = [_ for _ in _r.split('\n') if _ != '']
        if long:  # long == True
            _long_list = []
            for _ in _r:
                _ = _.split('  ')
                _long_list.append({'fileId': _[0],
                                   'srcWay': _[1],
                                   'dataTime': f'{_[2]} {_[3]}',
                                   'fileSize': _[4],
                                   'fileName': _[5]
                                   })
            return _long_list
        else:
            return [_[0] for _ in _r]

    # 列出未完成的大文件
    def list_unfinished_large_file(self, bucket_name):
        return self.__cli(f'b2 list-unfinished-large-files {bucket_name}')

    def list_part(self, large_file_id):
        return self.__cli(f'b2 list-parts {large_file_id}')

    # 列出应用程序的密匙  没有返回空字符串  <　未完成
    def list_key(self):
        """Lists the application keys for the current account.

        The columns in the output are:
           - ID of the application key
           - Name of the application key
           - Name of the bucket the key is restricted to, or '-' for no restriction
           - Date of expiration, or '-'
           - Time of expiration, or '-'
           - File name prefix, in single quotes
           - Command-separated list of capabilities

        None of the values contain whitespace.

        For keys restricted to buckets that do not exist any more, the bucket name is
        replaced with 'id=<bucketId>', because deleted buckets do not have names any
        more.

        Requires capability: listKeys
        :return: str
        """
        return self.__cli('b2 list-keys')
        #

    # 列出文件版本  <   未完成
    def list_file_versions(self, bucket_name, start_file: str = '', start_file_id: str = '',
                           max_show: int = '') -> json:
        """b2 list-file-versions <bucketName> [<startFileName>] [<startFileId>] [<maxToShow>]

        :return: JSON
        """
        return json.loads(self.__cli(f'b2 list-file-names {bucket_name}  {start_file} {start_file_id} {max_show}'))

    # 列出文件名列表
    def list_file_names(self, bucket_name, start_file: str = '', max_show: int = '') -> json:
        """b2 list-file-names <bucketName> [<startFileName>] [<maxToShow>]

        :return: JSON
        """
        return json.loads(self.__cli(f'b2 list-file-names {bucket_name}  {start_file}, {max_show}'))

    # 列出桶
    def list_bucket(self) -> list:
        """

        :return: list -> [dict -> {Id, status, name}, ...]
        """
        return [{'ID': bucket.split()[0], 'status': bucket.split()[1], 'name': bucket.split()[2]}
                for bucket in self.__cli(f'b2 list-buckets').split('\n') if bucket != ''
                ]

    # 通过FileId获取下载URL -- 私有文件需要额外的授权令牌
    def make_url(self, file_id):
        return self.__cli(f'b2 make-url {file_id}')

    # 同步两个文件夹
    def synchronize(self, source, destination, delete=False, keep_days=0, skip_newer=False,
                    replace_newer=False, compare_versions='modTime', compare_threshold=0,
                    threads=10, no_progress=False, dry_run=False, allow_empty_source=False,
                    exclude_regex='', include_regex='', exclude_dir_regex='', exclude_all_symlinks=False
                    ):
        """ b2 sync [--delete] [--keepDays N] [--skipNewer] [--replaceNewer] \
            [--compareVersions <option>] [--compareThreshold N] \
            [--threads N] [--noProgress] [--dryRun ] [--allowEmptySource ] \
            [--excludeRegex <regex> [--includeRegex <regex>]] \
            [--excludeDirRegex <regex>] \
            [--excludeAllSymlinks ] \
            <source> <destination>
        --> HELP
        Copies multiple files from source to destination.  Optionally
        deletes or hides destination files that the source does not have.
        将多个文件从源文件夹复制到目标文件夹。可选的删除和隐藏源中没有的文件。

        Progress is displayed on the console unless '--noProgress' is
        specified.  A list of actions taken is always printed.
        程序被显示在控制台上，除非‘--noProgress’被指定。一个活动的结果列表总是会被打印出来。

        Specify '--dryRun' to simulate the actions that would be taken.
        指定'--dryRun'来模拟将要采取的操作

        To allow sync to run when the source directory is empty, potentially
        deleting all files in a bucket, specify '--allowEmptySource'.
        The default is to fail when the specified source directory doesn't exist
        or is empty.  (This check only applies to version 1.0 and later.)
        指定'--allowEmptySource'时，当原文件夹是空的也允许继续同步，这可能睡删除桶中的所有内容。
        当原文件夹不存在或者是空的时，默认值时False。（这个检查仅仅用于1.0版本之后。）

        Users with high-performance networks, or file sets with very small
        files, will benefit from multi-threaded uploads.  The default number
        of threads is 10.  Experiment with the --threads parameter if the
        default is not working well.
        当用户使用高性能网络或者是小文件集合时，将受益于多线程上传。默认上传线程: 10。
        如果默认线程工作的不是很好，尝试更改--threads参数。

        Users with low-performance networks may benefit from reducing the
        number of threads.  Using just one thread will minimize the impact
        on other users of the network.
        当用户网络状况较差时，减少线程数将会获得好处。仅使用一个线程时对网络上的其他用户的影响最小。

        Note that using multiple threads will usually be detrimental to
        the other users on your network.
        注意使用多个线程通常不利于网络上的其他用户

        You can specify --excludeRegex to selectively ignore files that
        match the given pattern. Ignored files will not copy during
        the sync operation. The pattern is a regular expression
        that is tested against the full path of each file.
        你可以使用指定'--excludeRegex'参数有选择的忽略给定的匹配模式。
        被忽略的文件将不会再同步操作期间被复制。这个匹配模式是一个针对被检测的的每个文件的完整路径。

        You can specify --includeRegex to selectively override ignoring
        files that match the given --excludeRegex pattern by an
        --includeRegex pattern. Similarly to --excludeRegex, the pattern
        is a regular expression that is tested against the full path
        of each file.
        你可以指定‘--includeRegex’参数，以便通过--excludeRegex模式有选择地覆盖与给定--includeRegex模式匹配的文件。
        类似于--excludeRegex，这个规则是正则表达式，它针对每一个被检测的文件的完整路径。

        Note that --includeRegex cannot be used without --excludeRegex.
        注意：没有--excludeRegex参数时不可以指定--includeRegex参数。

        You can specify --excludeAllSymlinks to skip symlinks when
        syncing from a local source.
        你可以指定--excludeAllSymlinks来忽略符号链接（略快捷方式），当从本地文件为源同步时。

        When a directory is excluded by using --excludeDirRegex, all of
        the files within it are excluded, even if they match an --includeRegex
        pattern.   This means that there is no need to look inside excluded
        directories, and you can exclude directories containing files for which
        you don't have read permission and avoid getting errors.
        当使用--excludeDirRegex参数排除文件夹时，它里面的全部文件将被排除在外，即使匹配了一个--includeRegex规则。
        这意味着没有必要看排除目录里有什么，和你可以把没有阅读权限的的文件的目录排除，来避免错误。

        The --excludeDirRegex is a regular expression that is tested against
        the full path of each directory.  The path being matched does not have
        a trailing '/', so don't include on in your regular expression.
        --excludeDirRegex是一个正则表达式，匹配每一个文件夹的的完整路径。
        这个路径匹配的是一个没有尾'/'的路径，所以正则表达式中不要包含它。


        Multiple regex rules can be applied by supplying them as pipe
        delimited instructions. Note that the regex for this command
        is Python regex. Reference: https://docs.python.org/2/library/re.html.
        多数的正则规则可以作为分割指令的管子提供给他们应用。注意：这个正则规则是python的规则。

        Regular expressions are considered a match if they match a substring
        starting at the first character.  ".*e" will match "hello".  This is
        not ideal, but we will maintain this behavior for compatibility.
        If you want to match the entire path, put a "$" at the end of the
        regex, such as ".*llo$".
        如果它匹配了一个子字符串在第一个字符，正则表达式被认为是匹配的。".*e"将匹配"hello"。
        这是不理想的，但是为了兼容性，我们将保持这个行为。
        如果你想匹配完整的路径，    在正则表达式的结尾加一个"$"，例如：".*llo$".

        Files are considered to be the same if they have the same name
        and modification time.  This behaviour can be changed using the
        --compareVersions option.  Possible values are:
          'none':    Comparison using the file name only
          'modTime': Comparison using the modification time (default)
          'size':    Comparison using the file size
        A future enhancement may add the ability to compare the SHA1 checksum
        of the files.
        如果文件具有相同的文件名和修改时间则认为他们是相同的。这个行为可以使用--compareVersions选项更改。
        可使用的值：none：仅仅比较文件名；
                  modTime: 比较修改时间（默认）
                  size： 用文件大小比较。

        Fuzzy comparison of files based on modTime or size can be enabled by
        specifying the --compareThreshold option.  This will treat modTimes
        (in milliseconds) or sizes (in bytes) as the same if they are within
        the comparison threshold.  Files that match, within the threshold, will
        not be synced. Specifying --verbose and --dryRun can be useful to
        determine comparison value differences.
        基于修改时间和大小对文件进行模糊计较可以通过指定--compareThreshold选项可用来实现。
        它将对修改时间(以ms为单位)或者文件大小(以bytes为单位)在阈值内的视为相同文件。
        匹配的在阈值内的文件不会被同步。指定--verbose和--dryRun 对确定值的差异有用。

        One of the paths must be a local file path, and the other must be
        a B2 bucket path. Use "b2://<bucketName>/<prefix>" for B2 paths, e.g.
        "b2://my-bucket-name/a/path/prefix/".
        其中一条必须是本地路径，另一个必须是B2桶的路径。为B2的路径使用"b2://<bucketName>/<prefix>"；
        例如："b2://my-bucket-name/a/path/prefix/".

        When a destination file is present that is not in the source, the
        default is to leave it there.  Specifying --delete means to delete
        destination files that are not in the source.
        当目标文件夹存在而源文件夹不存在一个文件时，默认保留该文件。
        指定--delete意味着删除不存在于源中的目标文件。

        When the destination is B2, you have the option of leaving older
        versions in place.  Specifying --keepDays will delete any older
        versions more than the given number of days old, based on the
        modification time of the file.  This option is not available when
        the destination is a local folder.
        当目标是B2，你可以选择在适当的地方保留旧版本的文件。
        指定--keepDay将删除一些文件的最后修改时间超过给定数字天数的文件版本。
        当目标是本地文件夹时此选项不可用。

        Files at the source that have a newer modification time are always
        copied to the destination.  If the destination file is newer, the
        default is to report an error and stop.  But with --skipNewer set,
        those files will just be skipped.  With --replaceNewer set, the
        old file from the source will replace the newer one in the destination.
        更新的修改的源文件总是被复制到目标文件夹。如果目标文件是最新的，默认抛出错误并停止。
        但是--skipNewer被设定，这些文件仅会被跳过，--replaceNewer被设定，源中的旧文件将被替换为目标中的新文件。

        To make the destination exactly match the source, use:
            b2 sync --delete --replaceNewer ... ...
        要想源和目标完全匹配，使用 ……^

        WARNING: Using '--delete' deletes files!  We recommend not using it.
        If you use --keepDays instead, you will have some time to recover your
        files if you discover they are missing on the source end.
        警告：使用'--delete'删除文件！我们不建议使用它。
            如果你是用 --keepDays 代替，你有时候将会覆盖你的文件，当你发现在你源端找不到他们是

        To make the destination match the source, but retain previous versions
        for 30 days:
            b2 sync --keepDays 30 --replaceNewer ... b2://...
        使目标和源完全匹配但是保留以前版本文件：


        Example of sync being used with excludeRegex. This will ignore .DS_Store files
        and .Spotlight-V100 folders
            b2 sync -excludeRegex '(.*\\.DS_Store)|(.*\\.Spotlight-V100)' ... b2://...
        例如同步时使用了排除规则。这将忽略“.DOS_Store文件和.Spotlight-v100文件夹”

        Requires capabilities: listFiles, readFiles (for downloading), writeFiles (for uploading)
        需要的功能：列出文件：读取文件（为下载），写入文件（为上传）。

        :return:
        """
        if threads <= 0 or keep_days < 0 or compare_threshold < 0:
            raise ValueError(f'threads <= 0 or keep_days < 0 or compare_threshold < 0')
        _c = 'b2 sync '
        _c += '--delete ' if delete else ' '
        _c += f'--keepDays {keep_days} ' if keep_days else ' '
        _c += '--skipNewer ' if skip_newer else ' '
        _c += '--replaceNewer ' if replace_newer else ' '
        _c += f'--compareVersions {compare_versions} ' if compare_versions in ['none', 'size'] else ' '
        _c += f'--compareThreshold {compare_threshold} ' if compare_threshold else ' '
        _c += f'--threads {threads} ' if threads != 10 else ' '
        _c += f'--noProgress ' if no_progress else ' '
        _c += f'--dryRun  ' if dry_run else ' '
        _c += f'--allowEmptySource ' if allow_empty_source else ' '
        _c += f'--excludeRegex {exclude_regex} ' if exclude_regex else ' '
        _c += f'--includeRegex {include_regex} ' if include_regex and exclude_regex else ' '
        _c += f'--excludeDirRegex {exclude_dir_regex} ' if exclude_dir_regex else ' '
        _c += f'--excludeAllSymlinks ' if exclude_all_symlinks else ' '
        _c += f' {source} {destination}'
        # print(_c)
        # return self.__cli(_c)
        return self.__cli_os(_c)

    # 上传一个本地文件
    def upload_file(self, bucket_name, b2file_name, local_path,
                    sha1='', content_type='', info='', threads=10,
                    no_progress=False, min_part_size=100,
                    ):
        """b2 upload-file <bucketName> <localFilePath> <b2FileName>

        详细用法：

        b2 upload-file [--sha1 <sha1sum>] [--contentType <contentType>] \
        [--info <key>=<value>]* [--minPartSize N] \
        [--noProgress] [--threads N] <bucketName> <localFilePath> <b2FileName>

        Uploads one file to the given bucket.  Uploads the contents
        of the local file, and assigns the given name to the B2 file.

        By default, upload_file will compute the sha1 checksum of the file
        to be uploaded.  But, if you already have it, you can provide it
        on the command line to save a little time.

        Content type is optional.  If not set, it will be set based on the
        file extension.

        By default, the file is broken into as many parts as possible to
        maximize upload parallelism and increase speed.  The minimum that
        B2 allows is 100MB.  Setting --minPartSize to a larger value will
        reduce the number of parts uploaded when uploading a large file.

        The maximum number of threads to use to upload parts of a large file
        is specified by '--threads'.  It has no effect on small files (under 200MB).
        Default is 10.

        If the 'tqdm' library is installed, progress bar is displayed
        on stderr.  Without it, simple text progress is printed.
        Use '--noProgress' to disable progress reporting.

        Each fileInfo is of the form "a=b".

        Requires capability: writeFiles
        :return:
        """
        _c = 'b2 upload-file '
        _c += f'--sha1 {sha1} ' if sha1 else ' '
        _c += f'--contentType  {content_type} ' if content_type else ' '
        _c += f'--info {info} ' if info else ' '
        _c += f'--threads {threads} ' if threads != 10 and threads > 0 else ' '
        _c += f'--noProgress ' if no_progress else ' '
        _c += f'--minPartSize {min_part_size}' if min_part_size else ' '
        _c += f' {bucket_name} {local_path}  {b2file_name}'
        return self.__cli(_c)

    # 更新一个桶的信息
    def update_bucket(self, bucket_name, bucket_info: json = '', cors_rules: json = '',
                      lifecycle_rules: json = '', is_all_public: bool = None
                      ):
        """b2 update-bucket [--bucketInfo <json>] [--corsRules <json>]
                [--lifecycleRules <json>] <bucketName> [allPublic | allPrivate]

        Updates the bucketType of an existing bucket.  Prints the ID
        of the bucket updated.

        Optionally stores bucket info, CORS rules and lifecycle rules with the bucket.
        These can be given as JSON on the command line.

        Requires capability: writeBuckets
        :return:
        """
        _c = 'b2 update-bucket '
        _c += f' --bucketInfo {bucket_info} ' if bucket_info else ' '
        _c += f' --corsRules {cors_rules} ' if cors_rules else ' '
        _c += f' --lifecycleRules {lifecycle_rules} ' if lifecycle_rules else ' '
        _c += bucket_name
        _c += f' allPublic ' if is_all_public and is_all_public is not None else ' allPrivate '
        return self.__cli(_c)

    # 清除所有的未完成的大文件
    def cancel_all_unfinished_large_file(self, bucket_name):
        """b2 cancel-all-unfinished-large-files <bucketName>"""
        return self.__cli(f'b2 cancel-all-unfinished-large-files {bucket_name}')

    # 通过名字 下载文件
    def download_file_by_name(self, bucket_name, b2_name, local_path, no_progress=False):
        """b2 download-file-by-name [--noProgress] <bucketName> <fileName> <localFileName>"""
        return self.__cli(f'b2 download-file-by-name {"--noProgress" if no_progress else ""} '
                          f' {bucket_name} {b2_name} {local_path}')

    # 通过文件ID 下载文件
    def download_file_by_id(self, file_id, local_path, no_progress=False):
        """b2 download-file-by-id [--noProgress] <fileId> <localFileName>"""
        return self.__cli(f'b2 download-file-by-id {"--noProgress" if no_progress else ""}  '
                          f'{file_id} {local_path} ')


class B2AccountInfo(AbstractAccountInfo):
    """b2账户信息初始化"""
    def __init__(self, key_id, app_key):
        self.key_id, self.app_key = key_id, app_key

    def clear(self):
        """
        Removes all stored information
        """
        pass

    def refresh_entire_bucket_name_cache(self, name_id_iterable):
        """
        Removes all previous name-to-id mappings and stores new ones.

        :param name_id_iterable: a list of tuples of the form (name, id)
        :type name_id_iterable: list
        """
        pass

    def remove_bucket_name(self, bucket_name):
        """
        Removes one entry from the bucket name cache.

        :param bucket_name: a bucket name
        :type bucket_name: str
        """
        pass

    def save_bucket(self, bucket):
        """
        Remembers the ID for a bucket name.

        :param bucket: a Bucket object
        :type bucket: b2sdk.bucket.Bucket
        """
        pass

    def get_bucket_id_or_none_from_bucket_name(self, bucket_name):
        """
        Looks up the bucket ID for a given bucket name.

        :param bucket_name: a bucket name
        :type bucket_name: str
        :return bucket ID or None:
        :rtype: str, None
        """
        pass

    def clear_bucket_upload_data(self, bucket_id):
        """
        Removes all upload URLs for the given bucket.

        :param bucket_id: a bucket ID
        :type bucket_id: str
        """
        pass

    def get_account_id(self):
        """
        Returns account ID or raises MissingAccountData exception

        :rtype: str
        """
        pass

    def get_application_key_id(self):
        """
        Returns the application key ID used to authenticate

        :rtype: str
        """
        pass

    def get_account_auth_token(self):
        """
        Returns account_auth_token or raises MissingAccountData exception

        :rtype: str
        """
        pass

    def get_api_url(self):
        pass

    def get_application_key(self):
        pass

    def get_download_url(self):
        pass

    def get_realm(self):
        pass

    def get_minimum_part_size(self):
        pass

    def get_allowed(self):
        pass

    def _set_auth_data(self, account_id, auth_token, api_url, download_url, minimum_part_size, application_key, realm,
                       allowed, application_key_id):
        pass

    def take_bucket_upload_url(self, bucket_id):
        pass

    def put_bucket_upload_url(self, bucket_id, upload_url, upload_auth_token):
        pass

    def put_large_file_upload_url(self, file_id, upload_url, upload_auth_token):
        pass

    def take_large_file_upload_url(self, file_id):
        pass

    def clear_large_file_upload_urls(self, file_id):
        pass


class B2SDK(object):
    """通过SDK操作B2的文件数据。


    Initializes the API using the given account info.

    b2.api.param account_info: an instance of :class:`~b2sdk.account_info.upload_url_pool.UrlPoolAccountInfo`,
                         or any custom class derived from
                         :class:`~b2sdk.account_info.abstract.AbstractAccountInfo`
    b2.api.param cache: an instance of the one of the following classes:
                  :class:`~b2sdk.cache.DummyCache`, :class:`~b2sdk.cache.InMemoryCache`,
                  :class:`~b2sdk.cache.AuthInfoCache`,
                  or any custom class derived from :class:`~b2sdk.cache.AbstractCache`
    b2.api.param raw_api: an instance of one of the following classes:
                    :class:`~b2sdk.raw_api.B2RawApi`, :class:`~b2sdk.raw_simulator.RawSimulator`,
                    or any custom class derived from :class:`~b2sdk.raw_api.AbstractRawApi`
    b2.api.param max_upload_workers: a number of upload threads, default is 10
    b2.api.type max_upload_workers: int
        """
    def __init__(self, key_id=None, app_key=None):
        self.auth_info = B2CLI(key_id, app_key).get_auth_info()
        self.client = B2Api(UrlPoolAccountInfo(), )


if __name__ == '__main__':
    b2 = B2SDK()
    _ = b2.client.account_info
    print(_)
