import os
import tempfile
import unittest

from py2app._pkg_meta import update_metadata_cache_distlink


class TestUpdateMetadataCacheDistlink(unittest.TestCase):
    def scan(self, toplevels, filenames):
        with tempfile.TemporaryDirectory() as dn:
            dist_info = os.path.join(dn, "pkg-1.0.dist-info")
            os.mkdir(dist_info)
            with open(os.path.join(dist_info, "top_level.txt"), "w") as fp:
                fp.write("\n".join(toplevels) + "\n")
            for fn in filenames:
                with open(os.path.join(dn, fn), "w") as fp:
                    fp.write("x = 1\n")
            link = os.path.join(dn, "pkg.egg-link")
            with open(link, "w") as fp:
                fp.write(dn + "\n")

            infos = {}
            update_metadata_cache_distlink(infos, link)
            return {os.path.basename(path) for path in infos}

    def test_toplevel_module_ending_in_p_or_y(self):
        # "happy.py".rstrip(".py") is "ha", so such modules used to be
        # missed for editable installs.
        found = self.scan(["happy"], ["happy.py", "other.py"])
        self.assertIn("happy.py", found)
        self.assertNotIn("other.py", found)

    def test_no_false_positive_from_stripped_name(self):
        found = self.scan(["ha"], ["happy.py"])
        self.assertNotIn("happy.py", found)
