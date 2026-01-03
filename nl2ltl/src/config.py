
import abc


class Singleton(abc.ABCMeta, type):
    """
    Singleton metaclass for ensuring only one instance of a class.
    """

    _instances = {}

    def __call__(cls, *args, **kwargs):
        """Call method for the singleton metaclass."""
        if cls not in cls._instances:
            cls._instances[cls] = super(Singleton, cls).__call__(*args, **kwargs)
        return cls._instances[cls]


class AbstractSingleton(abc.ABC, metaclass=Singleton):
    """
    Abstract singleton class for ensuring only one instance of a class.
    """

    pass

class Config(metaclass=Singleton):
    def my_init(self, feed_num_step=1, use_guideline_num=8, gen_guideline_num=1):
        self.FEED_NUM_STEP = feed_num_step
        self.USE_GUIDELINE_NUM = use_guideline_num
        self.GEN_GUIDELINE_NUM = gen_guideline_num

        self.prompt_tokens = 0
        self.completion_tokens = 0
        self.total_tokens = 0

    