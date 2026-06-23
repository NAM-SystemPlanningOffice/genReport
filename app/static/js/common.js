/**
 * レポート照会システム 共通JavaScript
 */

// Flatpickr日本語設定
document.addEventListener('DOMContentLoaded', function() {
    // 日付ピッカー初期化
    initDatePickers();

    // アラートの自動クローズ
    autoCloseAlerts();
});

/**
 * 日付ピッカー初期化
 */
function initDatePickers() {
    const datepickers = document.querySelectorAll('.datepicker');
    if (datepickers.length > 0 && typeof flatpickr !== 'undefined') {
        flatpickr('.datepicker', {
            dateFormat: 'Y-m-d',
            locale: 'ja',
            allowInput: true,
            altInput: false
        });
    }
}

/**
 * アラートの自動クローズ（5秒後）
 */
function autoCloseAlerts() {
    const alerts = document.querySelectorAll('.alert:not(.alert-danger)');
    alerts.forEach(alert => {
        setTimeout(() => {
            const bsAlert = new bootstrap.Alert(alert);
            bsAlert.close();
        }, 5000);
    });
}

/**
 * 確認ダイアログ
 */
function confirmAction(message) {
    return confirm(message);
}

/**
 * ローディング表示
 */
function showLoading(buttonElement) {
    if (buttonElement) {
        buttonElement.disabled = true;
        buttonElement.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>処理中...';
    }
}

/**
 * ローディング非表示
 */
function hideLoading(buttonElement, originalText) {
    if (buttonElement) {
        buttonElement.disabled = false;
        buttonElement.innerHTML = originalText;
    }
}

/**
 * JSONバリデーション
 */
function validateJSON(jsonString) {
    try {
        JSON.parse(jsonString);
        return true;
    } catch (e) {
        return false;
    }
}

/**
 * フォームのリセット時にDatepickerもクリア
 */
document.addEventListener('DOMContentLoaded', function() {
    const forms = document.querySelectorAll('form');
    forms.forEach(form => {
        form.addEventListener('reset', function() {
            const datepickers = form.querySelectorAll('.datepicker');
            datepickers.forEach(input => {
                if (input._flatpickr) {
                    input._flatpickr.clear();
                }
            });
        });
    });
});
