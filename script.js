// ========================================================
// GLOBAL VARIABLES
// ========================================================

let transactions = [];

let editingId = null;


// ========================================================
// DOM ELEMENTS
// ========================================================

const monthPicker =
    document.getElementById("monthPicker");

const budgetInput =
    document.getElementById("budgetInput");

const setBudgetBtn =
    document.getElementById("setBudgetBtn");

const transactionForm =
    document.getElementById("transactionForm");

const transactionType =
    document.getElementById("transactionType");

const amountInput =
    document.getElementById("amount");

const categoryInput =
    document.getElementById("category");

const descriptionInput =
    document.getElementById("description");

const transactionDate =
    document.getElementById("transactionDate");

const transactionTable =
    document.getElementById("transactionTable");

const emptyState =
    document.getElementById("emptyState");

const searchInput =
    document.getElementById("searchInput");

const filterType =
    document.getElementById("filterType");

const saveBtn =
    document.getElementById("saveBtn");

const cancelEditBtn =
    document.getElementById("cancelEditBtn");

const exportBtn =
    document.getElementById("exportBtn");


// ========================================================
// DEFAULT DATE
// ========================================================

function getToday() {

    const today = new Date();

    const year =
        today.getFullYear();

    const month =
        String(
            today.getMonth() + 1
        ).padStart(2, "0");

    const day =
        String(
            today.getDate()
        ).padStart(2, "0");

    return `${year}-${month}-${day}`;
}


// ========================================================
// DEFAULT MONTH
// ========================================================

function getCurrentMonth() {

    return getToday().substring(
        0,
        7
    );
}


// ========================================================
// FORMAT CURRENCY
// ========================================================

function formatCurrency(amount) {

    return new Intl.NumberFormat(
        "en-IN",
        {
            style: "currency",
            currency: "INR",
            maximumFractionDigits: 2
        }
    ).format(amount);
}


// ========================================================
// SHOW TOAST
// ========================================================

function showToast(message) {

    const toast =
        document.getElementById("toast");

    toast.textContent = message;

    toast.classList.add("show");

    setTimeout(() => {

        toast.classList.remove("show");

    }, 2500);
}


// ========================================================
// LOAD DASHBOARD
// ========================================================

async function loadDashboard() {

    const month =
        monthPicker.value;

    try {

        const response =
            await fetch(
                `/api/dashboard?month=${month}`
            );

        const data =
            await response.json();

        document.getElementById(
            "budgetAmount"
        ).textContent =
            formatCurrency(
                data.budget
            );

        document.getElementById(
            "expenseAmount"
        ).textContent =
            formatCurrency(
                data.expense
            );

        document.getElementById(
            "remainingAmount"
        ).textContent =
            formatCurrency(
                data.remaining
            );

        document.getElementById(
            "incomeAmount"
        ).textContent =
            formatCurrency(
                data.income
            );


        // Put current budget into input

        budgetInput.value =
            data.budget || "";


        // Progress

        const progress =
            Math.min(
                data.percentage,
                100
            );

        document.getElementById(
            "progressFill"
        ).style.width =
            `${progress}%`;

        document.getElementById(
            "percentageText"
        ).textContent =
            `${data.percentage}%`;

        document.getElementById(
            "progressText"
        ).textContent =
            `${formatCurrency(data.expense)} spent of ${formatCurrency(data.budget)}`;


        const warning =
            document.getElementById(
                "budgetWarning"
            );


        if (data.over_budget) {

            warning.textContent =
                `⚠️ You are ${formatCurrency(
                    Math.abs(data.remaining)
                )} over your monthly budget!`;

        } else if (
            data.budget > 0 &&
            data.percentage >= 80
        ) {

            warning.textContent =
                "⚠️ You have used more than 80% of your budget.";

        } else {

            warning.textContent =
                "";
        }

    } catch (error) {

        console.error(error);

        showToast(
            "Unable to load dashboard."
        );
    }
}


// ========================================================
// LOAD TRANSACTIONS
// ========================================================

async function loadTransactions() {

    const month =
        monthPicker.value;

    try {

        const response =
            await fetch(
                `/api/transactions?month=${month}`
            );

        transactions =
            await response.json();

        renderTransactions();

    } catch (error) {

        console.error(error);

        showToast(
            "Unable to load transactions."
        );
    }
}


// ========================================================
// RENDER TRANSACTIONS
// ========================================================

function renderTransactions() {

    const search =
        searchInput.value
            .toLowerCase()
            .trim();

    const filter =
        filterType.value;


    const filtered =
        transactions.filter(
            transaction => {

                const matchesSearch =
                    transaction.category
                        .toLowerCase()
                        .includes(search)

                    ||

                    (
                        transaction.description ||
                        ""
                    )
                        .toLowerCase()
                        .includes(search)

                    ||

                    transaction.date
                        .includes(search);


                const matchesFilter =
                    filter === "All"
                    ||
                    transaction.transaction_type === filter;


                return (
                    matchesSearch
                    &&
                    matchesFilter
                );
            }
        );


    transactionTable.innerHTML = "";


    if (filtered.length === 0) {

        emptyState.style.display =
            "block";

        return;

    } else {

        emptyState.style.display =
            "none";
    }


    filtered.forEach(
        transaction => {

            const row =
                document.createElement(
                    "tr"
                );


            const isExpense =
                transaction.transaction_type
                === "Expense";


            const amountClass =
                isExpense
                ? "amount-expense"
                : "amount-income";


            const badgeClass =
                isExpense
                ? "type-expense"
                : "type-income";


            const sign =
                isExpense
                ? "-"
                : "+";


            row.innerHTML = `

                <td>
                    ${transaction.date}
                </td>

                <td>
                    <span class="type-badge ${badgeClass}">
                        ${transaction.transaction_type}
                    </span>
                </td>

                <td>
                    ${escapeHtml(
                        transaction.category
                    )}
                </td>

                <td>
                    ${escapeHtml(
                        transaction.description || "-"
                    )}
                </td>

                <td class="${amountClass}">
                    ${sign}${formatCurrency(
                        transaction.amount
                    )}
                </td>

                <td>

                    <div class="actions">

                        <button
                            class="edit-btn"
                            onclick="editTransaction(
                                ${transaction.id}
                            )"
                        >
                            Edit
                        </button>

                        <button
                            class="delete-btn"
                            onclick="deleteTransaction(
                                ${transaction.id}
                            )"
                        >
                            Delete
                        </button>

                    </div>

                </td>

            `;

            transactionTable.appendChild(
                row
            );

        }
    );
}


// ========================================================
// ESCAPE HTML
// ========================================================

function escapeHtml(value) {

    const div =
        document.createElement("div");

    div.textContent = value;

    return div.innerHTML;
}


// ========================================================
// ADD / UPDATE TRANSACTION
// ========================================================

transactionForm.addEventListener(
    "submit",
    async function (event) {

        event.preventDefault();


        const data = {

            transaction_type:
                transactionType.value,

            amount:
                amountInput.value,

            category:
                categoryInput.value,

            description:
                descriptionInput.value,

            date:
                transactionDate.value
        };


        try {

            let response;


            if (editingId) {

                response =
                    await fetch(
                        `/api/transactions/${editingId}`,
                        {
                            method: "PUT",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body:
                                JSON.stringify(data)
                        }
                    );

            } else {

                response =
                    await fetch(
                        "/api/transactions",
                        {
                            method: "POST",

                            headers: {
                                "Content-Type":
                                    "application/json"
                            },

                            body:
                                JSON.stringify(data)
                        }
                    );
            }


            const result =
                await response.json();


            if (!response.ok) {

                showToast(
                    result.error ||
                    "Something went wrong."
                );

                return;
            }


            if (editingId) {

                showToast(
                    "Transaction updated successfully!"
                );

            } else {

                showToast(
                    "Transaction added successfully!"
                );
            }


            resetForm();

            await refreshAll();

        } catch (error) {

            console.error(error);

            showToast(
                "Server error."
            );
        }

    }
);


// ========================================================
// EDIT TRANSACTION
// ========================================================

function editTransaction(id) {

    const transaction =
        transactions.find(
            item => item.id === id
        );


    if (!transaction) {
        return;
    }


    editingId = id;


    transactionType.value =
        transaction.transaction_type;

    amountInput.value =
        transaction.amount;

    categoryInput.value =
        transaction.category;

    descriptionInput.value =
        transaction.description || "";

    transactionDate.value =
        transaction.date;


    saveBtn.textContent =
        "Update Transaction";

    cancelEditBtn.classList.remove(
        "hidden"
    );


    document
        .getElementById("transactionForm")
        .scrollIntoView({
            behavior: "smooth"
        });
}


// ========================================================
// CANCEL EDIT
// ========================================================

cancelEditBtn.addEventListener(
    "click",
    resetForm
);


function resetForm() {

    editingId = null;

    transactionForm.reset();

    transactionType.value =
        "Expense";

    categoryInput.value =
        "Food";

    transactionDate.value =
        getToday();

    saveBtn.textContent =
        "Add Transaction";

    cancelEditBtn.classList.add(
        "hidden"
    );
}


// ========================================================
// DELETE TRANSACTION
// ========================================================

async function deleteTransaction(id) {

    const confirmed =
        confirm(
            "Are you sure you want to delete this transaction?"
        );


    if (!confirmed) {
        return;
    }


    try {

        const response =
            await fetch(
                `/api/transactions/${id}`,
                {
                    method: "DELETE"
                }
            );


        const result =
            await response.json();


        if (!response.ok) {

            showToast(
                result.error ||
                "Unable to delete transaction."
            );

            return;
        }


        showToast(
            "Transaction deleted successfully!"
        );


        await refreshAll();

    } catch (error) {

        console.error(error);

        showToast(
            "Server error."
        );
    }
}


// ========================================================
// SET MONTHLY BUDGET
// ========================================================

setBudgetBtn.addEventListener(
    "click",
    async function () {

        const budget =
            budgetInput.value;

        const month =
            monthPicker.value;


        if (
            budget === ""
            ||
            Number(budget) < 0
        ) {

            showToast(
                "Enter a valid budget."
            );

            return;
        }


        try {

            const response =
                await fetch(
                    "/api/budget",
                    {
                        method: "POST",

                        headers: {
                            "Content-Type":
                                "application/json"
                        },

                        body:
                            JSON.stringify({
                                month: month,
                                budget: Number(
                                    budget
                                )
                            })
                    }
                );


            const result =
                await response.json();


            if (!response.ok) {

                showToast(
                    result.error
                );

                return;
            }


            showToast(
                "Monthly budget updated!"
            );


            await refreshAll();

        } catch (error) {

            console.error(error);

            showToast(
                "Unable to update budget."
            );
        }

    }
);


// ========================================================
// CATEGORY ANALYTICS
// ========================================================

async function loadCategories() {

    const month =
        monthPicker.value;


    try {

        const response =
            await fetch(
                `/api/categories?month=${month}`
            );


        const categories =
            await response.json();


        const container =
            document.getElementById(
                "categoryAnalytics"
            );


        container.innerHTML = "";


        if (categories.length === 0) {

            container.innerHTML = `

                <div class="empty-state">

                    <div>📊</div>

                    <h3>
                        No expense data
                    </h3>

                    <p>
                        Add expenses to see analytics.
                    </p>

                </div>

            `;

            return;
        }


        const maxAmount =
            Math.max(
                ...categories.map(
                    item => item.amount
                )
            );


        categories.forEach(
            item => {

                const percentage =
                    (
                        item.amount /
                        maxAmount
                    ) * 100;


                const element =
                    document.createElement(
                        "div"
                    );


                element.className =
                    "category-item";


                element.innerHTML = `

                    <div class="category-name">
                        ${escapeHtml(
                            item.category
                        )}
                    </div>

                    <div class="category-bar">

                        <div
                            class="category-bar-fill"
                            style="width: ${percentage}%"
                        ></div>

                    </div>

                    <div class="category-amount">
                        ${formatCurrency(
                            item.amount
                        )}
                    </div>

                `;


                container.appendChild(
                    element
                );

            }
        );

    } catch (error) {

        console.error(error);
    }
}


// ========================================================
// EXPORT CSV
// ========================================================

exportBtn.addEventListener(
    "click",
    function () {

        const month =
            monthPicker.value;

        window.location.href =
            `/api/export?month=${month}`;
    }
);


// ========================================================
// SEARCH
// ========================================================

searchInput.addEventListener(
    "input",
    renderTransactions
);


// ========================================================
// FILTER
// ========================================================

filterType.addEventListener(
    "change",
    renderTransactions
);


// ========================================================
// MONTH CHANGE
// ========================================================

monthPicker.addEventListener(
    "change",
    async function () {

        resetForm();

        await refreshAll();

    }
);


// ========================================================
// REFRESH EVERYTHING
// ========================================================

async function refreshAll() {

    await loadDashboard();

    await loadTransactions();

    await loadCategories();

}


// ========================================================
// INITIALIZE
// ========================================================

function initialize() {

    monthPicker.value =
        getCurrentMonth();

    transactionDate.value =
        getToday();

    refreshAll();
}


initialize();