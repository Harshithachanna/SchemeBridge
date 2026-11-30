// CATEGORY FILTERING

const filterButtons = document.querySelectorAll(".filter-btn");

const schemeItems = document.querySelectorAll(".scheme-item");


filterButtons.forEach(button => {

    button.addEventListener("click", function () {

        filterButtons.forEach(btn => {
            btn.classList.remove("active");
        });

        this.classList.add("active");

        const category = this.dataset.filter;

        schemeItems.forEach(item => {

            if (
                category === "all" ||
                item.dataset.category === category
            ) {

                item.style.display = "";

            } else {

                item.style.display = "none";

            }

        });

    });

});


// SCHEME SEARCH

function searchSchemes() {

    const input = document
        .getElementById("schemeSearch")
        .value.toLowerCase();

    schemeItems.forEach(item => {

        const content = item.innerText.toLowerCase();

        if (content.includes(input)) {

            item.style.display = "";

        } else {

            item.style.display = "none";

        }

    });

}


// SEARCH WHEN PRESSING ENTER

document
    .getElementById("schemeSearch")
    .addEventListener("keypress", function(event) {

        if (event.key === "Enter") {

            searchSchemes();

        }

    });