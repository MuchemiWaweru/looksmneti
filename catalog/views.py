from functools import wraps
from django.shortcuts import render
from .models import Item, Category
from django.shortcuts import get_object_or_404, redirect
from django.urls import reverse
from django.contrib import messages
from django.views.decorators.http import require_POST
from .models import RegisteredMember
from .forms import ItemForm
from .models import ItemImage


def navigation_categories():
    categories = list(Category.objects.all())
    accessory_terms = ("accessor", "shoe", "footwear", "sock", "bag", "jewel", "watch", "belt")
    accessory_categories = [
        category for category in categories
        if any(term in category.name.lower() for term in accessory_terms)
    ]
    clothing_categories = [
        category for category in categories
        if category not in accessory_categories
    ]
    return {
        "categories": categories,
        "clothing_categories": clothing_categories,
        "accessory_categories": accessory_categories,
    }


def registered_id_required(view_func):
    @wraps(view_func)
    def wrapped(request, *args, **kwargs):
        member_id = request.session.get("registered_member_id")
        if not member_id:
            return redirect(f"{reverse('registered_id_login')}?next={request.get_full_path()}")
        member = RegisteredMember.objects.filter(
            registered_id=member_id,
            is_active=True,
        ).first()
        if member is None:
            request.session.pop("registered_member_id", None)
            return redirect(f"{reverse('registered_id_login')}?next={request.get_full_path()}")
        request.registered_member = member
        return view_func(request, *args, **kwargs)
    return wrapped


@require_POST
def registered_id_logout(request):
    request.session.pop("registered_member_id", None)
    return redirect("registered_id_login")


def registered_id_login(request):
    if request.session.get("registered_member_id"):
        return redirect(request.GET.get("next") or "home")

    if request.method == "POST":
        registered_id = request.POST.get("registered_id", "").strip()
        member = RegisteredMember.objects.filter(
            registered_id=registered_id,
            is_active=True,
        ).first()
        if member is None:
            messages.error(request, "That registered ID was not found or is inactive.")
        else:
            request.session["registered_member_id"] = member.registered_id
            return redirect(request.POST.get("next") or "home")

    context = navigation_categories()
    context.update({
        "next": request.GET.get("next") or "",
        "is_catalog_user": False,
    })
    return render(request, "catalog/login.html", context)


@registered_id_required
def home(request):
    context = navigation_categories()
    context.update({
        "is_catalog_user": True,
        "is_lookstaff": request.registered_member.is_staff,
        "is_product_page": False,
    })
    return render(request, "catalog/home.html", context)


@registered_id_required
def edit_item(request, item_id):
    if not request.registered_member.is_staff:
        return redirect("catalog_list")
    item = get_object_or_404(Item, id=item_id)
    if request.method == "POST":
        form = ItemForm(request.POST, request.FILES, instance=item)
        if form.is_valid():
            item = form.save()
            for image in form.cleaned_data["pictures"]:
                ItemImage.objects.create(item=item, image=image)
            return redirect("catalog_list")
    else:
        form = ItemForm(instance=item)
    return render(request, "catalog/item_form.html", {
        "form": form,
        "item": item,
        "is_edit": True,
    })


@registered_id_required
def add_item(request):
    if not request.registered_member.is_staff:
        return redirect("catalog_list")
    if request.method == "POST":
        form = ItemForm(request.POST, request.FILES)
        if form.is_valid():
            item = form.save()
            for image in form.cleaned_data["pictures"]:
                ItemImage.objects.create(item=item, image=image)
            return redirect("catalog_list")
    else:
        form = ItemForm()
    return render(request, "catalog/item_form.html", {
        "form": form,
        "is_edit": False,
    })

@registered_id_required
def delete_item(request, item_id):
    if not request.registered_member.is_staff:
        return redirect("catalog_list")
    item = get_object_or_404(Item, id=item_id)
    item.delete()
    return redirect("catalog_list")

@registered_id_required
def catalog_list(request):
    items = Item.objects.all().prefetch_related("images")

    # Get filter values
    search_query = request.GET.get("search", "")
    category_filter = request.GET.get("category", "")
    status_filter = request.GET.get("status", "")
    size_filter = request.GET.get("size", "")
    min_price = request.GET.get("min_price", "")
    max_price = request.GET.get("max_price", "")
    # Apply filters
    if search_query:
        items = items.filter(name__icontains=search_query)
    if category_filter:
        items = items.filter(category__id=category_filter)
    if status_filter:
        items = items.filter(status=status_filter)
    if size_filter:
        items = items.filter(size__iexact=size_filter)
    if min_price:
        items = items.filter(price__gte=min_price)
    if max_price:
        items = items.filter(price__lte=max_price)

    # Check user role
    is_lookstaff = request.registered_member.is_staff

    context = navigation_categories()
    context.update({
        "items": items,
        "search_query": search_query,
        "category_filter": category_filter,
        "status_filter": status_filter,
        "size_filter": size_filter,
        "min_price": min_price,
        "max_price": max_price,
        "is_lookstaff": is_lookstaff,
        "is_catalog_user": True,
        "is_product_page": True,
    })
    return render(request, "catalog/catalog_list.html", context)