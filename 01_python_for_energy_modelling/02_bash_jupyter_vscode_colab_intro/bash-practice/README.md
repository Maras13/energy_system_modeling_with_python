# Bash command-line practice

Optional. A puzzle that teaches the command line: eleven characters are hidden in a folder of exercises,
and you find them by navigating, listing, reading, copying and deleting files.

**Part of** the optional refreshers in [Module 01](../../) · **Background** [`bash.md`](../bash.md)

![The solution word, eleven boxes](solution.png)

The commands work in the Linux terminal, the macOS terminal (zsh behaves the same for everything here)
and Git Bash on Windows. You need Python 3 for the last step.

## Get ready

1. Unzip [`bash_tutorial.zip`](bash_tutorial.zip) somewhere you keep your work.
2. Open a terminal and `cd` into the `bash_tutorial` folder.
3. Type `ls`. You should see this:

![The bash_tutorial folder listed with ls](preparations.png)

## 1 · Directories and files

**Navigate.** The first character is in a folder called `solution_1.1` somewhere under `exercise_1/`.

```bash
cd <folder>      # move into a folder (no angle brackets)
ls               # list what is in it
cd ..            # one level up
cd ~             # back to your home folder
```

**Show hidden files.** The second character is in the same folder, in a hidden file: `ls -a`.

**Run a program.** Go back to `exercise_1/directoryB/` and run the shell script there to get the third character:

```bash
source program.sh
```

Press **Tab** after the first letters of a file or folder name and the shell completes it.

**Find a file's size.** In `exercise_1/directoryC/`, run `ls -l`. The size of the text file, in bytes, is
the code of the fourth character in the
[table of printable ASCII characters](https://en.wikipedia.org/wiki/ASCII#Printable_characters): 65 bytes would be `A`.

![ASCII table](ASCII-Table-wide.svg)

<details>
<summary>On Windows and getting an odd number?</summary>

Windows can count line endings differently. The file is 69 bytes.
</details>

## 2 · Reading and editing text

**Read a file.** The fifth character is inside `exercise_2/solution_2.1.txt`. Open it with `less <file>`
and press `q` to quit.

**Edit a file.** Create a file in `exercise_2/` with the nano editor, `nano <file>`, write something
(the letters so far), then save and exit. The shortcuts are listed at the bottom of the screen, and `^`
means the Control key. The sixth character is the letter that follows `^` in the shortcut for saving
("Write Out").

`man <command>` shows the manual of any command; press `q` to leave it.

## 3 · Copying and removing files

Go to `exercise_3/`.

**Copy.** Create a folder `solution/` and copy the files from `part1/` and `part2/` into it:

```bash
mkdir solution
cp part1/* solution/
cp part2/* solution/
ls -l solution/
```

The listing points to characters seven and eight. What does `*` match?

**Remove.** In `data/`, delete every file with a `Y` in its name. `rm <file>` removes one file, and `*` is
a wildcard: `rm ju*` removes `junk.txt`, `juniper.txt` and `june.docx`. The files that remain give
characters nine and ten.

> **Careful:** there is no undo for `rm`. A wildcard in the wrong folder can delete everything.
> `rmdir <folder>` removes an empty folder; `rm -r <folder>` removes a folder and everything in it.

## 4 · Running Python

Go to `exercise_4/` and run the script to print the last character:

```bash
python3 file.py
```

## More practice

**The locked chest**

1. Create a folder `secret_chamber/` with an empty file `chest` in it.
2. Write the word *treasure* into `chest`.
3. Lock it: remove read and write permission for everybody (this does not work in Git Bash).
4. Go up one level and hide the chamber by renaming it to `.secret_chamber/`.
5. Try to read the chest again.

**Fruit**

1. Create a folder `fruit/` with seven empty files such as `apple` and `banana`.
2. Store all file names in a text file.
3. List the names that contain the letter `a`, and store them in a second file.
4. Use `diff` to find the names without an `a`.

## Check yourself

- What does `cd ..` do?
- What is the difference between `cd home/` and `cd /home`?
- Explain the output of `ls -la`.
- How do you repeat the last command?
- When does Tab completion work?
- How do you look up the documentation of a command?
