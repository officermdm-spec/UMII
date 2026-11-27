from django.test import TestCase

from apps.vendors.forms import VendorForm


class VendorFormLabelTests(TestCase):
    def test_vendor_form_uses_clear_contact_and_address_labels(self):
        form = VendorForm()

        self.assertEqual(form.fields["contact_person"].label, "Contact Person Name")
        self.assertEqual(form.fields["address"].label, "Complete Address")
