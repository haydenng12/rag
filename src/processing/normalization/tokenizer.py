import re

STOP = set("the a an and is was are were of for to from in on what how much does did do "
           "when which who this that at by it my show me please tell about".split())


def tokens(text):
    for word in re.findall(r"\w+(?:[.-]\w+)*", text.casefold().replace("_", " ")):
        if word not in STOP:
            yield word
