from urllib.parse import urlsplit
from xml.sax.saxutils import escape

from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.contrib import messages
from django.shortcuts import redirect
from django.shortcuts import render
from django.urls import reverse
from django.utils import timezone

from .forms import EarlyAccessForm
from .models import BlogPost
from .models import EarlyAccessUser
from .models import WebsitePage


def home_page(request):
    form = EarlyAccessForm()

    if request.method == "POST":
        form = EarlyAccessForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data["email"]
            _, created = EarlyAccessUser.objects.get_or_create(email=email)
            if created:
                messages.success(
                    request,
                    "Thanks! Adhi will personally verify your request and email you instructions to access your account.",
                )
            else:
                messages.info(request, "You're already on the early access list.")
            return redirect("home_page")

        email_errors = form.errors.get("email")
        message = email_errors[0] if email_errors else "Unable to submit your request. Please try again."
        messages.error(request, message)

    return render(request, "website/home.html", {"early_access_form": form})


def blog_index(request):
    posts = BlogPost.objects.filter(status=BlogPost.Status.PUBLISHED, published_at__lte=timezone.now())
    return render(request, "website/blog/index.html", {"posts": posts})


def blog_detail(request, slug):
    post = get_object_or_404(
        BlogPost,
        slug=slug,
        status=BlogPost.Status.PUBLISHED,
        published_at__lte=timezone.now(),
    )
    return render(request, "website/blog/detail.html", {"post": post})


def privacy_policy(request):
    return render(request, "website/legal/privacy.html")


def terms_of_service(request):
    return render(request, "website/legal/terms.html")


def refund_policy(request):
    return render(request, "website/legal/refund.html")


def website_page(request, slug):
    page = get_object_or_404(WebsitePage, slug=slug, is_published=True)
    return render(request, "website/page/detail.html", {"page": page})


def status_page(request):
    coding_origin = settings.HACKERLEAP_CODE
    website_host = request.get_host().split(":", 1)[0].lower().rstrip(".")
    is_local_coding_origin = urlsplit(coding_origin).hostname in {"localhost", "127.0.0.1", "::1"}
    if website_host in {"hackerleap.com", "www.hackerleap.com"} and is_local_coding_origin:
        coding_origin = "https://code.hackerleap.com"

    return render(request, "website/status.html", {
        "coding_health_url": f"{coding_origin.rstrip('/')}/health",
    })


def sitemap_xml(request):
    now = timezone.now()
    urls = [
        {"loc": request.build_absolute_uri(reverse("public_resume_landing")), "changefreq": "monthly", "priority": "0.9"},
        {"loc": request.build_absolute_uri(reverse("home_page")), "changefreq": "weekly", "priority": "1.0"},
        {"loc": request.build_absolute_uri(reverse("blog_index")), "changefreq": "weekly", "priority": "0.8"},
        {"loc": request.build_absolute_uri(reverse("privacy_policy")), "changefreq": "yearly", "priority": "0.3"},
        {"loc": request.build_absolute_uri(reverse("terms_of_service")), "changefreq": "yearly", "priority": "0.3"},
        {"loc": request.build_absolute_uri(reverse("status_page")), "changefreq": "monthly", "priority": "0.3"},
        {"loc": request.build_absolute_uri(reverse("refund_policy")), "changefreq": "yearly", "priority": "0.3"},
    ]

    pages = WebsitePage.objects.filter(is_published=True)
    for page in pages:
        route_name = "about_page" if page.slug == "about" else "faq_page" if page.slug == "faq" else None
        if route_name is None:
            continue
        urls.append(
            {
                "loc": request.build_absolute_uri(reverse(route_name)),
                "lastmod": page.updated_at.date().isoformat(),
                "changefreq": "monthly",
                "priority": "0.7",
            }
        )

    posts = BlogPost.objects.filter(status=BlogPost.Status.PUBLISHED, published_at__lte=now)
    for post in posts:
        urls.append(
            {
                "loc": request.build_absolute_uri(reverse("blog_detail", kwargs={"slug": post.slug})),
                "lastmod": post.updated_at.date().isoformat(),
                "changefreq": "monthly",
                "priority": "0.7",
            }
        )

    lines = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for url in urls:
        lines.append("  <url>")
        lines.append(f"    <loc>{escape(url['loc'])}</loc>")
        if url.get("lastmod"):
            lines.append(f"    <lastmod>{url['lastmod']}</lastmod>")
        lines.append(f"    <changefreq>{url['changefreq']}</changefreq>")
        lines.append(f"    <priority>{url['priority']}</priority>")
        lines.append("  </url>")
    lines.append("</urlset>")
    return HttpResponse("\n".join(lines), content_type="application/xml")


def robots_txt(request):
    sitemap_url = request.build_absolute_uri(reverse("sitemap_xml"))
    content = "\n".join(
        [
            "User-agent: *",
            "Allow: /",
            "Disallow: /app/",
            "Disallow: /api/",
            "Disallow: /admin/",
            "Disallow: /resume-builder/edit/",
            "Disallow: /resume-builder/preview/",
            "Disallow: /resume-builder/export/",
            "Disallow: /resume-builder/pdf/",
            "Disallow: /resume-builder/transfer/",
            "Disallow: /resume-builder/claim/",
            f"Sitemap: {sitemap_url}",
            "",
        ]
    )
    return HttpResponse(content, content_type="text/plain")


def render_error_page(request, status_code, title, message):
    return render(
        request,
        "errors/error.html",
        {
            "status_code": status_code,
            "error_title": title,
            "error_message": message,
            "primary_url": reverse("product_dashboard") if request.user.is_authenticated else reverse("home_page"),
            "primary_label": "Go to dashboard" if request.user.is_authenticated else "Go home",
        },
        status=status_code,
    )


def page_not_found(request, exception):
    return render_error_page(
        request,
        404,
        "Page not found",
        "The page you are looking for does not exist or may have moved.",
    )


def server_error(request):
    return render_error_page(
        request,
        500,
        "Something went wrong",
        "We could not load this page right now. Please try again in a little while.",
    )
