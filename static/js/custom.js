/**
 * 社区宠物服务平台 - 自定义JavaScript
 */

// DOM加载完成后执行
document.addEventListener('DOMContentLoaded', function() {
    // 初始化所有工具提示
    var tooltipTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="tooltip"]'));
    var tooltipList = tooltipTriggerList.map(function (tooltipTriggerEl) {
        return new bootstrap.Tooltip(tooltipTriggerEl);
    });

    // 初始化所有弹出框
    var popoverTriggerList = [].slice.call(document.querySelectorAll('[data-bs-toggle="popover"]'));
    var popoverList = popoverTriggerList.map(function (popoverTriggerEl) {
        return new bootstrap.Popover(popoverTriggerEl);
    });

    // 自动关闭警告框
    setTimeout(function() {
        var alerts = document.querySelectorAll('.alert:not(.alert-permanent)');
        alerts.forEach(function(alert) {
            var bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        });
    }, 5000);

    // 图片预览功能
    initImagePreview();
    
    // 表单验证增强
    initFormValidation();
    
    // 确认对话框
    initConfirmDialogs();
});

/**
 * 图片预览功能
 */
function initImagePreview() {
    var imageInputs = document.querySelectorAll('input[type="file"][accept*="image"]');
    
    imageInputs.forEach(function(input) {
        input.addEventListener('change', function(e) {
            var file = e.target.files[0];
            if (file) {
                var reader = new FileReader();
                var previewId = input.getAttribute('data-preview');
                var preview = document.getElementById(previewId);
                
                if (preview) {
                    reader.onload = function(e) {
                        preview.src = e.target.result;
                        preview.style.display = 'block';
                    };
                    reader.readAsDataURL(file);
                }
            }
        });
    });
}

/**
 * 表单验证增强
 */
function initFormValidation() {
    var forms = document.querySelectorAll('.needs-validation');
    
    forms.forEach(function(form) {
        form.addEventListener('submit', function(event) {
            if (!form.checkValidity()) {
                event.preventDefault();
                event.stopPropagation();
            }
            form.classList.add('was-validated');
        }, false);
    });
}

/**
 * 确认对话框
 */
function initConfirmDialogs() {
    var confirmLinks = document.querySelectorAll('[data-confirm]');
    
    confirmLinks.forEach(function(link) {
        link.addEventListener('click', function(e) {
            var message = link.getAttribute('data-confirm');
            if (!confirm(message)) {
                e.preventDefault();
            }
        });
    });
}

/**
 * 显示加载动画
 */
function showLoading(element) {
    if (typeof element === 'string') {
        element = document.querySelector(element);
    }
    if (element) {
        element.innerHTML = '<div class="spinner-wrapper"><div class="spinner-border text-primary" role="status"><span class="visually-hidden">加载中...</span></div></div>';
    }
}

/**
 * AJAX请求封装
 */
function ajaxRequest(url, options) {
    options = options || {};
    var method = options.method || 'GET';
    var data = options.data || null;
    var headers = options.headers || {};
    
    return fetch(url, {
        method: method,
        headers: Object.assign({
            'X-Requested-With': 'XMLHttpRequest'
        }, headers),
        body: data
    }).then(function(response) {
        if (!response.ok) {
            throw new Error('Network response was not ok');
        }
        return response.json();
    });
}

/**
 * 格式化日期
 */
function formatDate(date, format) {
    format = format || 'YYYY-MM-DD';
    var d = new Date(date);
    var year = d.getFullYear();
    var month = String(d.getMonth() + 1).padStart(2, '0');
    var day = String(d.getDate()).padStart(2, '0');
    
    return format
        .replace('YYYY', year)
        .replace('MM', month)
        .replace('DD', day);
}

/**
 * 星级评分组件
 */
function initStarRating(container, input) {
    var stars = container.querySelectorAll('.star');
    var ratingInput = document.querySelector(input);
    
    stars.forEach(function(star, index) {
        star.addEventListener('click', function() {
            var rating = index + 1;
            ratingInput.value = rating;
            updateStars(stars, rating);
        });
        
        star.addEventListener('mouseenter', function() {
            updateStars(stars, index + 1);
        });
    });
    
    container.addEventListener('mouseleave', function() {
        var currentRating = parseInt(ratingInput.value) || 0;
        updateStars(stars, currentRating);
    });
}

function updateStars(stars, rating) {
    stars.forEach(function(star, index) {
        if (index < rating) {
            star.classList.add('active');
            star.classList.remove('bi-star');
            star.classList.add('bi-star-fill');
        } else {
            star.classList.remove('active');
            star.classList.remove('bi-star-fill');
            star.classList.add('bi-star');
        }
    });
}

/**
 * 倒计时功能
 */
function countdown(element, endTime, callback) {
    var end = new Date(endTime).getTime();
    
    var timer = setInterval(function() {
        var now = new Date().getTime();
        var distance = end - now;
        
        if (distance < 0) {
            clearInterval(timer);
            if (callback) callback();
            return;
        }
        
        var days = Math.floor(distance / (1000 * 60 * 60 * 24));
        var hours = Math.floor((distance % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60));
        var minutes = Math.floor((distance % (1000 * 60 * 60)) / (1000 * 60));
        var seconds = Math.floor((distance % (1000 * 60)) / 1000);
        
        element.textContent = days + '天 ' + hours + '时 ' + minutes + '分 ' + seconds + '秒';
    }, 1000);
}

/**
 * 平滑滚动到指定元素
 */
function scrollToElement(element, offset) {
    offset = offset || 80;
    if (typeof element === 'string') {
        element = document.querySelector(element);
    }
    if (element) {
        var top = element.getBoundingClientRect().top + window.pageYOffset - offset;
        window.scrollTo({ top: top, behavior: 'smooth' });
    }
}

/**
 * 懒加载图片
 */
function lazyLoadImages() {
    var images = document.querySelectorAll('img[data-src]');
    
    var imageObserver = new IntersectionObserver(function(entries, observer) {
        entries.forEach(function(entry) {
            if (entry.isIntersecting) {
                var img = entry.target;
                img.src = img.dataset.src;
                img.removeAttribute('data-src');
                imageObserver.unobserve(img);
            }
        });
    });
    
    images.forEach(function(img) {
        imageObserver.observe(img);
    });
}

// 页面加载完成后初始化懒加载
window.addEventListener('load', lazyLoadImages);
