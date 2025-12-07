import re
from zipfile import ZipFile
from rarfile import RarFile
from abc import abstractmethod
from natsort import natsorted
from pathlib import Path
from py7zr import SevenZipFile

"""
/mnt/data/dir1/dir2/vol1.zip/image.jpg
/mnt/data/dir1/dir2/volumes.zip/volume1.zip/image.jpg
"""


class ArchivePath:
    supported_suffix = [".zip", ".rar", ".7z"]

    def __init__(self, path: str | None):
        """
        if ends with / means archive,
        if ends with suffix means file

        if zip file, vol1.zip/ is archive.
        """
        self.path = path
        if self.path is None:
            self.path = str(Path.home()) + "/"

        if len(self.path) == 0:
            self.path = str(Path.home()) + "/"

        if self.path[-4:] in self.supported_suffix:
            self.path += "/"

        if self.path[0] != "/":
            self.path = str(Path.home()) + "/"

        if (
            Path.home() not in Path(self.path).parents
            and Path("/mnt") not in Path(self.path).parents
        ):
            self.path = str(Path.home()) + "/"

        self.is_archive = self.path.endswith("/")
        self.is_root = self.path == str(Path.home()) + "/" or self.path == "/mnt/"
        if self.is_root:
            self.parent = None
            self.parents = []
            return

        if self.is_archive:
            self.parent = self.__class__(re.sub(r"/[^/]*/$", "/", self.path))
        else:
            self.parent = self.__class__(re.sub(r"/[^/]*$", "/", self.path))

        self.parents = self.__parents()

    def suffix(self):
        # remove last /
        return self.path.split(".")[-1]

    def __parents(self):
        current = self.parent
        parents = []
        while True:
            if current is None:
                raise ValueError("parent is None")
            if current.is_root:
                parents.append(current)
                break
            parents.append(current)
            current = current.parent
        return parents

    def __eq__(self, other):
        return self.path == other.path

    def __repr__(self):
        return self.path

    def __str__(self):
        return self.path


class Archive:
    def __init__(self, path: str | None):
        self.path = ArchivePath(path)

    def list(self) -> list[str]:
        """
        if zip, rar, 7z and so on, extract file recursively.
        if simple directory, trace only

        if zip, rar, 7z and so on, ends with /

        /mnt/
        /mnt/data/
        /mnt/data/1.zip/
        /mnt/data/1.zip/2/
        /mnt/data/1.zip/2/3.zip
        /mnt/data/1.zip/2/3.zip/4.jpg
        """
        print(f"list {self.path}")

        if Path(str(self.path)).is_dir():
            dirs = natsorted(
                [
                    str(x.resolve()) + "/"
                    for x in Path(str(self.path)).glob("*")
                    if x.is_dir() and not x.name.startswith(".")
                ]
            )
            files = natsorted(
                [
                    str(x.resolve())
                    for x in Path(str(self.path)).glob("*")
                    if x.is_file() and not x.name.startswith(".")
                ]
            )
            if self.path.parent is None:
                return dirs + files
            else:
                return [str(self.path.parent)] + dirs + files
        if Path(str(self.path)).is_file():
            return self.parse(self.path)

        print("is not dir")
        for parent in self.path.parents:
            if not Path(str(parent)).is_file():
                continue
            return self.parse(parent)

        return []

    def parent(self):
        return str(self.path.parent)

    def parse(self, parent: ArchivePath):
        match parent.suffix():
            case "zip/":
                archive = ZipArchive(parent, self.path)
            case "rar/":
                archive = RarArchive(parent, self.path)
            case "7z/":
                archive = SevenZipArchive(parent, self.path)
            case _:
                return []

        return archive.list()

    @abstractmethod
    def get(self):
        """
        return Archive itself
        """
        return ["Yet to implement"]

    def __call__(self):
        if self.path.is_archive:
            return self.list()
        else:
            return self.get()


class NestedArchive:
    def __init__(self, archive_path: ArchivePath, path: ArchivePath):
        self.archive_path = archive_path
        self.path = path

    @abstractmethod
    def list(self):
        pass


class ZipArchive(NestedArchive):
    def list(self):
        # remove last /
        with ZipFile(str(self.archive_path)[:-1]) as zf:
            file_list = natsorted(zf.namelist())

        file_list = [str(self.archive_path) + x for x in file_list]

        # search longest match
        longest_match_list = []
        for file in file_list:
            if file.startswith(str(self.path)):
                longest_match_list.append(file)

        if longest_match_list:
            return natsorted([x for x in longest_match_list if x != "."])

        # means that nested archive
        raise NotImplementedError("Yet")


class RarArchive(NestedArchive):
    def list(self):
        with RarFile(str(self.path)) as rf:
            file_list = natsorted(rf.namelist())

        file_list = [self.path + x for x in file_list]

        # search longest match
        longest_match_list = []
        for file in file_list:
            if file.startswith(str(self.path)):
                longest_match_list.append(file)

        if longest_match_list:
            return natsorted([x for x in longest_match_list if x.name[0] != "."])

        # means that nested archive
        raise NotImplementedError("Yet")


class SevenZipArchive(NestedArchive):
    def list(self):
        with SevenZipFile(str(self.path)) as sf:
            file_list = natsorted(sf.namelist())

        file_list = [self.path + x for x in file_list]

        # search longest match
        longest_match_list = []
        for file in file_list:
            if file.startswith(str(self.path)):
                longest_match_list.append(file)

        if longest_match_list:
            return natsorted([x for x in longest_match_list if x.name[0] != "."])

        # means that nested archive
        raise NotImplementedError("Yet")


def main():
    for parents in ArchivePath("/mnt/data/dir1/dir2/vol1.zip/image.jpg").parents:
        print(parents)
        print(f"suffix: {parents.suffix()}")
        print(f"is archive: {parents.is_archive}")


if __name__ == "__main__":
    main()
