# -*- coding: utf-8 -*-
# C:\boatrace\UI\Helpers\Custum_object.py

class CstmDict:
    def __init__(self, keys=None, values=None, **kwargs):

        super().__setattr__("_keys", [])
        super().__setattr__("_values", [])
        super().__setattr__("_key_to_idx", {})

        if keys is not None and values is not None:
            if len(keys) != len(values):
                raise ValueError("キーと値の数が一致しません。")
            for k, v in zip(keys, values):
                self[k] = v
        elif isinstance(keys, dict):
            for k, v in keys.items():
                self[k] = v
        for k, v in kwargs.items():
            self[k] = v

    # ------------------------------------------------------
    def __getitem__(self, key):

        if isinstance(key, str):
            return self._values[self._key_to_idx[key]]
        elif isinstance(key, (int, slice)):
            return self._values[key]

        raise TypeError("キーは文字列、整数、またはスライスである必要があります。")

    # ------------------------------------------------------
    def __setitem__(self, key, value):

        if isinstance(key, str):
            if key in self._key_to_idx:
                self._values[self._key_to_idx[key]] = value
            else:
                self._key_to_idx[key] = len(self._keys)
                self._keys.append(key)
                self._values.append(value)
        elif isinstance(key, (int, slice)):
            self._values[key] = value
        else:
            raise TypeError("キーは文字列、整数、またはスライスである必要があります。")

    # ------------------------------------------------------
    def __delitem__(self, key):

        if isinstance(key, str):
            idx = self._key_to_idx[key]
        elif isinstance(key, int):
            idx = key if key >= 0 else len(self._keys) + key
            if not (0 <= idx < len(self._keys)):
                raise IndexError("インデックスが範囲外です。")
        else:
            raise TypeError("削除には文字列または整数を指定してください。")

        del self._keys[idx]
        del self._values[idx]

        self._rebuild_index()

    # ------------------------------------------------------
    def _rebuild_index(self):
        super().__setattr__("_key_to_idx", {k:i for i, k in enumerate(self._keys)})

    # ------------------------------------------------------
    def __getattr__(self, name):

        try:
            return self[name]
        except KeyError:
            raise AttributeError(f"'HybridRow' オブジェクトに属性 '{name}' はありません。")

    # ------------------------------------------------------
    def __setattr__(self, name, value):

        if name in ("_keys", "_values", "_key_to_idx"):
            super().__setattr__(name, value)
        else:
            self[name] = value

    # ------------------------------------------------------
    def __delattr__(self, name):

        try:
            del self[name]
        except KeyError:
            raise AttributeError(f"'HybridRow' オブジェクトに属性 '{name}' はありません。")

    # ------------------------------------------------------
    def get(self, key, default=None):
        return self[key] if key in self._key_to_idx else default
    # ------------------------
    def keys(self):
        return tuple(self._keys)
    # ------------------------
    def values(self):
        return tuple(self._values)
    # ------------------------
    def items(self):
        return zip(self._keys, self._values)
    # ------------------------
    def update(self, other=(), **kwargs):

        if hasattr(other, "items"):
            for k, v in other.items():
                self[k] = v
        else:
            for k, v in other:
                self[k] = v
        for k, v in kwargs.items():
            self[k] = v

    # ------------------------------------------------------
    def pop(self, key, *default):

        if len(default) > 1:
            raise TypeError(f"pop expected at most 2 arguments, got {1 + len(default)}")
        if isinstance(key, str):
            if key in self._key_to_idx:
                val = self[key]
                del self[key]
                return val
            elif default:
                return default[0]
            raise KeyError(key)
        elif isinstance(key, int):
            val = self._values[key]
            del self[key]
            return val

        raise TypeError("キーは文字列または整数である必要があります。")

    # ------------------------------------------------------
    def setdefault(self, key, default=None):

        if key not in self._key_to_idx:
            self[key] = default

        return self[key]

    # ------------------------------------------------------
    def clear(self):

        self._keys.clear()
        self._values.clear()
        self._key_to_idx.clear()

    # ------------------------------------------------------
    def __contains__(self, item):
        return item in self._key_to_idx
    # ------------------------
    def __len__(self):
        return len(self._values)
    # ------------------------
    def __iter__(self):
        return iter(self._values)
    # ------------------------------------------------------
    def __eq__(self, other):

        if isinstance(other, HybridRow):
            return self._keys == other._keys and self._values == other._values
        if isinstance(other, dict):
            return dict(self.items()) == other
        if isinstance(other, (list, tuple)):
            return self._values == list(other)
        return False

    # ------------------------------------------------------
    def __repr__(self):

        items_str = ", ".join(f"{k!r}: {v!r}" for k, v in self.items())
        return f"HybridRow({{{items_str}}})"
