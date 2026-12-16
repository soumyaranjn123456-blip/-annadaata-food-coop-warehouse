from django import forms


class ItemEntryForm(forms.Form):
    name = forms.CharField(max_length=20)
    quantity = forms.IntegerField(min_value=1)
    price = forms.DecimalField(max_digits=10, decimal_places=2, min_value=0)


class InventoryActionForm(forms.Form):
    item_id = forms.IntegerField(min_value=1)
    quantity = forms.IntegerField(min_value=1)
