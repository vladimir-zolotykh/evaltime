#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# PYTHON_ARGCOMPLETE_OK
class MyMeta(type):
    def __str__(cls):
        return "Beautiful class '%s'" % cls.__name__


class MyClass:
    __metaclass__ = MyMeta


x = MyClass()
print(type(x))


# ------------------------------------------------------------------------
class Bunch(object):
    def __init__(self, **fields):
        self.__dict__ = fields


p = Bunch(x=2.3, y=4.5)
print(p)
# ------------------------------------------------------------------------
import warnings


class metaMetaBunch(type):
    """
    metaclass for new and improved "Bunch": implicitly defines __slots__,
    __init__ and __repr__ from variables bound in class scope.
    A class statement for an instance of metaMetaBunch (i.e., for a class
    whose metaclass is metaMetaBunch) must define only class-scope data
    attributes (and possibly special methods, but NOT __init__ and
    __repr__!). metaMetaBunch removes the data attributes from class
    scope, snuggles them instead as items in a class-scope dict named
    __dflts__, and puts in the class a __slots__ with those attributes'
    names, an __init__ that takes as optional keyword arguments each of
    them (using the values in __dflts__ as defaults for missing ones), and
    a __repr__ that shows the repr of each attribute that differs from its
    default value (the output of __repr__ can be passed to __eval__ to
    make an equal instance, as per the usual convention in the matter, if
    each of the non-default-valued attributes respects the convention too)
    """

    def __new__(mcl, classname, bases, classdict):
        """
        Everything needs to be done in __new__, since type.__new__ is
        where __slots__ are taken into account.
        """

        # define as local functions the __init__ and __repr__ that we'll
        # use in the new class
        def __init__(self, **kw):
            """
            Simplistic __init__: first set all attributes to default
            values, then override those explicitly passed in kw.
            """
            for k in self.__dflts__:
                setattr(self, k, self.__dflts__[k])
            for k in kw:
                setattr(self, k, kw[k])

                def __repr__(self):
                    """
                    Clever __repr__: show only attributes that differ from the
                    respective default values, for compactness.
                    """
                    rep = [
                        "%s=%r" % (k, getattr(self, k))
                        for k in self.__dflts__
                        if getattr(self, k) != self.__dflts__[k]
                    ]

                    return "%s(%s)" % (classname, ", ".join(rep))

                # build the newdict that we'll use as class-dict for the new class
                newdict = {
                    "__slots__": [],
                    "__dflts__": {},
                    "__init__": __init__,
                    "__repr__": __repr__,
                }
                for k in classdict:
                    if k.startswith("__") and k.endswith("__"):
                        # special methods: copy to newdict, warn about conflicts
                        if k in newdict:
                            warnings.warn(
                                "Can't set attr %r in bunch-class %r" % (k, classname)
                            )
                        else:
                            newdict[k] = classdict[k]
                    else:
                        # class variables, store name in __slots__, and name and
                        # value as an item in __dflts__
                        newdict["__slots__"].append(k)
                        newdict["__dflts__"][k] = classdict[k]
                        # finally delegate the rest of the work to type.__new__
                        return super(metaMetaBunch, mcl).__new__(
                            mcl, classname, bases, newdict
                        )


class MetaBunch(object):
    """
    For convenience: inheriting from MetaBunch can be used to get
    the new metaclass (same as defining __metaclass__ yourself).
    """

    __metaclass__ = metaMetaBunch


# ------------------------------------------------------------------------


class Point(MetaBunch):
    """
    A point has x and y coordinates, defaulting to 0.0, and a color,
    defaulting to 'gray' -- and nothing more, except what Python and
    the metaclass conspire to add, such as _ _init_ _ and _ _repr_ _
    """

    x = 0.0
    y = 0.0
    color = "gray"


# example uses of class Point
q = Point()
print(q)
# prints: Point( )
p = Point(x=1.2, y=3.4)
print(p)
# prints: Point(y=3.399999999, x=1.2)
