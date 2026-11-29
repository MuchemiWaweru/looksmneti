from django import forms

from .models import Category, Item


class MultipleFileInput(forms.ClearableFileInput):
    allow_multiple_selected = True


class MultipleImageField(forms.ImageField):
    def __init__(self, *args, **kwargs):
        kwargs.setdefault("widget", MultipleFileInput(attrs={"multiple": True}))
        kwargs.setdefault("required", False)
        super().__init__(*args, **kwargs)

    def clean(self, data, initial=None):
        if not data:
            return []
        if not isinstance(data, (list, tuple)):
            data = [data]
        return [super(MultipleImageField, self).clean(file, initial) for file in data]


class ItemForm(forms.ModelForm):
    pictures = MultipleImageField(label="Product images")
    new_category = forms.CharField(
        label="Or create a new category",
        max_length=100,
        required=False,
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["category"].required = False

    def clean(self):
        cleaned_data = super().clean()
        category_name = cleaned_data.get("new_category", "").strip()
        cleaned_data["new_category"] = category_name
        if category_name:
            cleaned_data["category"] = None
        elif not cleaned_data.get("category"):
            self.add_error(
                "category",
                "Select a category or enter a new category name.",
            )
        if not self.instance.pk and not cleaned_data.get("pictures"):
            self.add_error("pictures", "Upload at least one product image.")
        return cleaned_data

    def _get_validation_exclusions(self):
        exclude = super()._get_validation_exclusions()
        if self.cleaned_data.get("new_category"):
            exclude.add("category")
        return exclude

    def save(self, commit=True):
        item = super().save(commit=False)
        pictures = self.cleaned_data.get("pictures", [])
        if not item.pk and pictures:
            item.picture = pictures[0]
        category_name = self.cleaned_data.get("new_category", "")
        if category_name:
            category = Category.objects.filter(name__iexact=category_name).first()
            if category is None:
                category = Category(name=category_name)
                if commit:
                    category.save()
            item.category = category

        if commit:
            item.save()
            self.save_m2m()
        return item

    class Meta:
        model = Item
        fields = ("name", "price", "size", "category")
