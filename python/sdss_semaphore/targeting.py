import numpy as np
import os
import warnings
from typing import Union, Tuple, Iterable, Optional, List
from sdss_semaphore import BaseFlags, cached_class_property, logger
import importlib.resources as resources
from glob import glob
import re

class BaseTargetingFlags(BaseFlags):

    """A base class for communicating SDSS-V targeting information with flags."""

    @property
    def all_mappers(self) -> Tuple[str]:
        """Return a tuple of all mappers."""
        return self._all_attributes("mapper")
    
    @property
    def all_programs(self) -> Tuple[str]:
        """Return a list of all programs."""
        return self._all_attributes("program")
    
    @property
    def all_carton_names(self) -> Tuple[str]:
        """Return a list of all carton names."""
        return self._all_attributes("name")
    
    @property
    def all_alt_carton_names(self) -> Tuple[str]:
        """Return a list of all alternative carton names."""
        return self._all_attributes("alt_name")

    @property
    def all_alt_programs(self) -> Tuple[str]:
        """Return a list of all alternative carton programs."""
        return self._all_attributes("alt_program")
    
    def in_carton_label(self, label: str) -> np.array:
        """
        Return a N-length boolean array indicating whether the items are assigned to the carton with the given label.
        
        :param label:
            The carton label.
        """
        return self.is_attribute_set("label", label)

    def in_carton_pk(self, carton_pk: int) -> np.array:
        """
        Return an N-length boolean array indicating whether the items are assigned to the carton with the given primary key.

        :param carton_pk:
            The carton primary key.            
        """
        return self.is_attribute_set("carton_pk", carton_pk)

    def in_carton_name(self, name: str) -> np.array:
        """
        Return an N-length boolean array indicating whether the items are assigned to a carton with the given name.
        
        :param name:
            The flag name.
        """
        return self.is_attribute_set("name", name)

    def in_mapper(self, mapper: str) -> np.array:
        """
        Return an N-length boolean array indicating whether the items are assigned to any cartons with the given mapper.
        
        :param mapper:
            The mapper name.
        """
        return self.is_attribute_set("mapper", mapper)

    def in_program(self, program: str) -> np.array:
        """
        Return an N-length boolean array indicating whether the items are assigned to any cartons with the given program.
        
        :param program:
            The program name.
        """
        return self.is_attribute_set("program", program)
    
    def in_alt_name(self, alt_name: str) -> np.array:
        """
        Return an N-length boolean array indicating whether the items are assigned to any cartons with the given alternative name.

        :param alt_name:
            The alternative flag name.
        """
        return self.is_attribute_set("alt_name", alt_name)        

    def in_alt_program(self, alt_program: str) -> np.array:
        """
        Return an N-length boolean array indicating whether the items are assigned to any cartons with the given alternative program.

        :param alt_program:
            The alternative program name.
        """
        return self.is_attribute_set("alt_program", alt_program)

    def get_carton_pk(self, index: int = None) -> Tuple[str]:
        """
        Returns the Tuple of list of carton pks for a target
        If a list or numpy array of indices is provided, it returns a list of 1-element Tuples,
            each matching the corresponding index.

        :param index:
            The index of the Target in the TargetingFlag array
        """
        return self.get_attribute("carton_pk", index)

    def get_carton_label(self, index: Union[int, List[int], np.ndarray] = None) -> Tuple[str]:
        """
        Returns the Tuple of list of carton cables for a target
        If an index is provided it returns a 1-element Tuple matching that index
        If a list or numpy array of indices is provided, it returns a list of 1-element Tuples,
            each matching the corresponding index.

        :param index:
            The index or indices of the Target in the TargetingFlag array
        """
        
        return self.get_attribute("label", index)

    def get_carton_name(self, index: int = None) -> Tuple[str]:
        """
        Returns the Tuple of list of cartons names for a target
        If an index is provided it returns a 1-element Tuple matching that index
        If a list or numpy array of indices is provided, it returns a list of 1-element Tuples,
            each matching the corresponding index.

        :param index:
            The index of the Target in the TargetingFlag array
        """
        return self.get_attribute("name", index)

    def get_mapper(self, index: int = None) -> Tuple[str]:
        """
        Returns the Tuple of list of mappers for a target
        If an index is provided it returns a 1-element Tuple matching that index
        If a list or numpy array of indices is provided, it returns a list of 1-element Tuples,
            each matching the corresponding index.

        :param index:
            The index of the Target in the TargetingFlag array
        """
        return self.get_attribute("mapper", index)

    def get_program(self, index: int = None) -> Tuple[str]:
        """
        Returns the Tuple of list of alt_program for a target
        If an index is provided it returns a 1-element Tuple matching that index
        If a list or numpy array of indices is provided, it returns a list of 1-element Tuples,
            each matching the corresponding index.

        :param index:
            The index of the Target in the TargetingFlag array
        """
        return self.get_attribute("program", index)
        
    def get_alt_name(self, index: int = None) -> Tuple[str]:
        """
        Returns the Tuple of list of alt_name for a target
        If an index is provided it returns a 1-element Tuple matching that index
        If a list or numpy array of indices is provided, it returns a list of 1-element Tuples,
            each matching the corresponding index.

        :param index:
            The index of the Target in the TargetingFlag array
        """
        return self.get_attribute("alt_name", index)

    def get_alt_program(self, index: int = None) -> Tuple[str]:
        """
        Returns the Tuple of list of alt_program for a target
        If an index is provided it returns a 1-element Tuple matching that index
        If a list or numpy array of indices is provided, it returns a list of 1-element Tuples,
            each matching the corresponding index.

        :param index:
            The index of the Target in the TargetingFlag array
        """
        return self.get_attribute("alt_program", index)

    def count(self, skip_empty: bool = False) -> dict:
        """
        Return a dictionary containing the number of items assigned by each carton label.

        :param skip_empty: [optional]
            Skip cartons with no items assigned to them.
        
        :returns:
            A dictionary with carton labels as keys and item counts as values.
        """
        return self._count(
            { attrs["label"]: [bit] for bit, attrs in self.mapping.items() }, 
            skip_empty=skip_empty
        )

    def set_bit_by_carton_pk(self, index: int, carton_pk: int):
        """
        Set the bit for the carton with the given primary key.

        :param index:
            The index of the item to set.

        :param carton_pk:
            The carton primary key.        
        """
        bit = self.bit_position_from_carton_pk[carton_pk]
        return self.set_bit(index, bit)

    @cached_class_property
    def bit_position_from_carton_pk(self):
        """
        Return a dictionary with carton primary keys as keys, and bit positions as values.
        
        This is a helper method for efficiency creating large `TargetingFlags` objects.
        """
        return { attrs["carton_pk"]: bit for bit, attrs in self.mapping.items() }

    @cached_class_property
    def version(self):
        raise NotImplementedError(f"`version` must be defined in subclass")
        
    @cached_class_property
    def _ver_name(self):
        raise NotImplementedError(f"`ver_name` must be defined in subclass")

    @cached_class_property
    def _MAPPING_BASENAME(self):
        raise NotImplementedError(f"`_MAPPING_BASENAME` must be defined in subclass")

    @classmethod
    def _resolve_mapping_config(cls):
        """Return available mapping versions"""
        pass

    @classmethod
    def _get_mapping_class(cls):
        """Resolve the version from arguments/environment."""
        pass

    @classmethod
    def _get_mapping_path(cls):
        """Validate and return the mapping resource for one survey/version."""
        pass    

class InvalidVersionWarning(Warning):
    """Custom warning for invalid version values."""
    pass

class InvalidSurveyError(ValueError):
    """Raised when no target mapping exists for the requested survey."""
    pass

class TargetingFlags(BaseTargetingFlags):

    """Communicating with SDSS targeting flags."""

    _mapping_classes = {}
    dtype, n_bits = (np.uint8, 8)
    version = None
    survey = None
    _ver_name = 'SDSSC2BV'

    _MAPPING_BASENAME = "{survey}_target_{version}_with_groups.csv"

    @staticmethod
    def _get_ver_name(survey: str) -> str:
        if survey == "sdss5":
            return "SDSSC2BV"
        return f"{survey.upper()}CBV"

    @staticmethod
    def _normalize_survey(survey: str) -> str:
        roman = {
            "I": 1,
            "II": 2,
            "III": 3,
            "IV": 4,
            "V": 5,
            "VI": 6,
            "VII": 7,
        }

        survey = survey.lower()
        match = re.fullmatch(r"sdss-?([ivx]+)", survey, re.IGNORECASE)

        if match:
            numeral = match.group(1).upper()
            if numeral in roman:
                return f"sdss{roman[numeral]}"

        return survey

    @classmethod
    def _resolve_mapping_config(
        cls,
        survey: Optional[str] = None,
        sdssc2bv: Optional[int] = None,
    ) -> Tuple[str, int]:
        """Resolve the survey and mapping version from arguments/environment."""

        survey = cls._normalize_survey(survey or "sdss5")
        ver_name = cls._get_ver_name(survey)

        # An explicitly supplied value always wins.
        if sdssc2bv is not None:
            return survey, int(sdssc2bv)

        # Use the survey-specific environment variable.
        version = os.getenv(ver_name)
        if version is not None:
            return survey, int(version)

        # Otherwise use the latest available mapping for this survey.
        return survey, max(cls._available_mapping_versions(survey))
    
    @classmethod
    def _get_mapping_class(cls, survey, version):
        key = (survey, version)
    
        if key in cls._mapping_classes:
            return cls._mapping_classes[key]

        path, basename = cls._get_mapping_path(version, survey)

        mapping_class = type(
            f"{cls.__name__}_{survey}_{version}",
            (cls,),
            {
                "survey": survey,
                "version": version,
                "MAPPING_PATH": os.path.dirname(str(path)),
                "MAPPING_BASENAME": basename,
                "_ver_name": cls._get_ver_name(survey),
            },
        )

        cls._mapping_classes[key] = mapping_class
        return mapping_class

    @classmethod
    def _available_mapping_versions(cls, survey: str) -> List[int]:
        """Return available mapping versions for one survey."""
        package = __name__.split(".")[0]

        try:  # Python 3.9+
            etc = resources.files(package).joinpath("etc")
            mapping_names = {item.name for item in etc.iterdir()}

        except AttributeError:  # Python 3.7–3.8
            mapping_names = set(resources.contents(f"{package}.etc"))

        prefix = f"{survey}_target_"
        suffix = "_with_groups.csv"

        versions = []
        for name in mapping_names:
            if name.startswith(prefix) and name.endswith(suffix):
                version_text = name[len(prefix):-len(suffix)]
                try:
                    versions.append(int(version_text))
                except ValueError:
                    pass

        if not versions:
            raise InvalidSurveyError(
                f"survey = {survey!r} is invalid or has no mapping files"
            )

        return sorted(versions)

    @classmethod
    def _get_mapping_path(cls, version: int, survey: str):
        """Validate and return the mapping resource for one survey/version."""
        package = __name__.split(".")[0]
        basename = cls._MAPPING_BASENAME.format(
            survey=survey,
            version=version,
        )

        try:  # Python 3.9+
            etc = resources.files(package).joinpath("etc")
            mapping_names = {item.name for item in etc.iterdir()}
            path = etc.joinpath(basename)

        except AttributeError:  # Python 3.7–3.8
            etc_package = f"{package}.etc"
            mapping_names = set(resources.contents(etc_package))

            try:
                with resources.path(etc_package, basename) as resource_path:
                    path = str(resource_path)
            except FileNotFoundError:
                path = ""

        if basename not in mapping_names:
            survey_prefix = f"{survey}_target_"
            version_suffix = f"_target_{version}_with_groups.csv"

            survey_exists = any(
                name.startswith(survey_prefix) for name in mapping_names
            )

            if not survey_exists:
                raise InvalidSurveyError(
                    f"survey = {survey!r} is invalid"
                )

            warnings.warn(
                f"SDSSC2BV_{survey.upper()} = {version} is invalid",
                InvalidVersionWarning,
            )
            raise ValueError(
                f"No mapping exists for survey={survey!r}, version={version}"
            )

        return path, basename

    def __new__(cls, array=None, sdssc2bv=None, survey=None, *args, **kwargs):
        # Only redirect construction of the public base class.
        if cls is TargetingFlags:
            survey, sdssc2bv = cls._resolve_mapping_config(
                survey=survey,
                sdssc2bv=sdssc2bv,
            )
            mapping_class = cls._get_mapping_class(
                survey=survey,
                version=sdssc2bv,
            )
            return object.__new__(mapping_class)

        # A configured subclass is being instantiated.
        return object.__new__(cls)

    def __init__(self,
                 array: Optional[Union[np.ndarray, Iterable[Iterable[int]],
                                 Iterable[bytearray], Iterable['BaseFlags']]] = None, #Flag array
                 sdssc2bv: Optional[int] = None, #manually set the Carton to bit version
                 survey: Optional[str] = None, #set survey for mappint file
                 *params,  # *params for extra (unexpected) positional arguments
                 **kwargs  # **kwargs for extra (unexpected) keyword arguments
                 ) -> None:
        """Initialize TargetingFlags with an optional sdssc2bv value."""

        super().__init__(array)

