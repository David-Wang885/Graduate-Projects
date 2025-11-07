App = {
  web3Provider: null,
  contracts: {},

  init: async function() {

    // Load votes from local storage
    App.votes = JSON.parse(localStorage.getItem('petVotes')) || {};

    $.getJSON('pets.json', function(data) {

      // Initialize App.votes if not already initialized
      if (!App.votes) {
        App.votes = Array(data.length).fill(0);
      }
      var petsRow = $('#petsRow');
      var petTemplate = $('#petTemplate');

      for (var i = 0; i < data.length; i++) {
        petTemplate.find('.panel-title').text(data[i].name);
        petTemplate.find('img').attr('src', data[i].picture);
        petTemplate.find('.pet-breed').text(data[i].breed);
        petTemplate.find('.pet-age').text(data[i].age);
        petTemplate.find('.pet-location').text(data[i].location);
        petTemplate.find('.vote-count').text(App.votes[i] || 0);
        petTemplate.find('.btn-adopt').attr('data-id', data[i].id);
        petTemplate.find('.btn-vote').attr('data-id', data[i].id);

        petsRow.append(petTemplate.html());
      }
    });

    await App.initWeb3();
    App.markAdopted();
    App.bindEvents();
  },

  initWeb3: async function() {
    if (window.ethereum) {
        App.web3Provider = window.ethereum;
        try {
            await window.ethereum.request({ method: 'eth_requestAccounts' });
        } catch (error) {
            console.error("User denied account access");
        }
    } else if (window.web3) {
        App.web3Provider = window.web3.currentProvider;
    } else {
        App.web3Provider = new Web3.providers.HttpProvider('http://localhost:7545');
    }
    web3 = new Web3(App.web3Provider);

    return App.initContract();
  },

  initContract: function() {
    return new Promise((resolve, reject) => {
      $.getJSON('Adoption.json', function(data) {
          var AdoptionArtifact = data;
          App.contracts.Adoption = TruffleContract(AdoptionArtifact);
          App.contracts.Adoption.setProvider(App.web3Provider);
          App.displayTotalDonations();

          App.contracts.Adoption.deployed().then(function(instance) {
              console.log("Contract deployed at address: ", instance.address);
              resolve(instance);
          }).catch(function(err) {
              console.error("Failed to deploy contract: ", err);
              reject(err);
          });

          App.bindEvents();
      }).fail(function(jqxhr, textStatus, error) {
          var err = textStatus + ", " + error;
          console.error("Failed to load contract data: " + err);
          reject(err);
      });
    });
  },

  bindEvents: function() {
    $(document).off('click', '.btn-adopt').on('click', '.btn-adopt', App.handleAdopt);
    $(document).off('click', '.btn-vote').on('click', '.btn-vote', App.handleVote);
    $(document).off('click', '#donateButton').on('click', '#donateButton', App.handleDonation);
    $('#filterButton').off('click').on('click', App.filterPets);
    $('#mostAdoptedBreed').off('click', 'a').on('click', 'a', function(event) {
      event.preventDefault(); // Prevent default link behavior
      App.displayMostAdoptedBreed(); // Call function to display the breed
    });
},


  markAdopted: function() {
    App.contracts.Adoption.deployed().then(function(instance) {
      return instance.getAdopters.call();
    }).then(function(adopters) {
      for (var i = 0; i < adopters.length; i++) {
        var petElement = $('.panel-pet').eq(i);
        if (adopters[i] !== '0x0000000000000000000000000000000000000000') {
          petElement.find('.btn-adopt').text('Adopted').attr('disabled', true);
          petElement.find('.btn-vote').attr('disabled', true); // Disable voting for adopted pets
        } else {
          petElement.find('.btn-adopt').text('Adopt').attr('disabled', false);
          petElement.find('.btn-vote').attr('disabled', false); // Enable voting for available pets
        }
      }
    }).catch(function(err) {
      console.log(err.message);
    });
  },

  handleAdopt: function(event) {
    event.preventDefault();
    console.log("handleAdopt triggered");
    var petId = parseInt($(event.target).data('id'));
    console.log("Adopting pet with ID:", petId); // Debugging line
    web3.eth.getAccounts(function(error, accounts) {
      if (error) {
        console.log(error);
      }

      var account = accounts[0];

      App.contracts.Adoption.deployed().then(function(instance) {
        return instance.adopt(petId, { from: account });
      }).then(function(result) {
        console.log("Adopt transaction result:", result); // Debugging line
        App.markAdopted(); // Refresh adopted status
        $('#mostAdoptedBreed').html('<a href="#">Click to see</a>'); // Display "Click to see" button
      }).catch(function(err) {
        console.log(err.message);
      });
    });
  },

  filterPets: function() {
    var breed = $('#breedFilter').val().toLowerCase();
    var minAge = $('#minAgeFilter').val();
    var maxAge = $('#maxAgeFilter').val();
    var location = $('#locationFilter').val().toLowerCase();
    var status = $('#statusFilter').val();

    App.contracts.Adoption.deployed().then(function(instance) {
      return instance.getAdopters.call();
    }).then(function(adopters) {
      $.getJSON('pets.json', function(data) {
        var petsRow = $('#petsRow');
        petsRow.empty();
        var petTemplate = $('#petTemplate');

        for (var i = 0; i < data.length; i++) {
          var pet = data[i];
          var matchesFilter = true;

          if (status === "available" && adopters[i] !== '0x0000000000000000000000000000000000000000') {
            continue;
          }
          if (status === "adopted" && adopters[i] === '0x0000000000000000000000000000000000000000') {
            continue;
          }

          if (breed && pet.breed.toLowerCase() !== breed) {
            matchesFilter = false;
          }
          if (minAge && pet.age < minAge) {
            matchesFilter = false;
          }
          if (maxAge && pet.age > maxAge) {
            matchesFilter = false;
          }
          if (location && pet.location.toLowerCase() !== location) {
            matchesFilter = false;
          }

          if (matchesFilter) {
            petTemplate.find('.panel-title').text(pet.name);
            petTemplate.find('img').attr('src', pet.picture);
            petTemplate.find('.pet-breed').text(pet.breed);
            petTemplate.find('.pet-age').text(pet.age);
            petTemplate.find('.pet-location').text(pet.location);
            petTemplate.find('.btn-adopt').attr('data-id', pet.id);

            if (status === "adopted") {
              petTemplate.find('.btn-adopt').text('Adopted').attr('disabled', true);
              petTemplate.find('.btn-vote').attr('disabled', true); // Disable voting for adopted pets
            } else {
              petTemplate.find('.btn-adopt').text('Adopt').attr('disabled', false);
              petTemplate.find('.btn-vote').attr('disabled', false); // Enable voting for available pets
            }
            petsRow.append(petTemplate.html());
          }
        }
      });
    }).catch(function(err) {
      console.log(err.message);
    });
  },

  filterByMostAdoptedBreed: function() {
    App.contracts.Adoption.deployed().then(function(instance) {
      return instance.getMostAdoptedBreed.call();
    }).then(function(mostAdoptedBreed) {
      $('#breedFilter').val(mostAdoptedBreed);
      App.filterPets();
    }).catch(function(err) {
      console.log(err.message);
    });
  },

  displayMostAdoptedBreed: function() {
    App.contracts.Adoption.deployed().then(function(instance) {
        return instance.getMostAdoptedBreed.call(); // Assuming a single breed result now
    }).then(function(result) {
        console.log("Raw Most Adopted Breeds:", result); // Log the result
        if (result.length > 0) {
            $('#mostAdoptedBreed').text(result);
        } else {
            $('#mostAdoptedBreed').text("None");
        }
    }).catch(function(err) {
        console.log(err.message);
    });
  },

  handleVote: function(event) {
    event.preventDefault();
    console.log("Vote button clicked!");
    var petId = parseInt($(event.target).data('id'));
    var voteCountElement = $(event.target).closest('.panel-pet').find('.vote-count');

    // Get the current vote count
    var currentVotes = parseInt(voteCountElement.text());

    // Increment the vote count in the UI
    var newVotes = currentVotes + 1;
    voteCountElement.text(newVotes);

    // Save the updated vote count in local storage
    App.votes[petId] = newVotes;
    localStorage.setItem('petVotes', JSON.stringify(App.votes));
  },


  handleDonation: function(event) {
    event.preventDefault();
  
    var donationAmount = $('#donationAmount').val();
    var donationInWei = donationAmount * Math.pow(10, 18)
  
    web3.eth.getAccounts(function(error, accounts) {
      if (error) {
        console.log(error);
      }
  
      var account = accounts[0];
  
      App.contracts.Adoption.deployed().then(function(instance) {
        return instance.donate({ from: account, value: donationInWei});
      }).then(function(result) {
        App.totalDonations += parseFloat(donationAmount); // Update total donations
        App.displayTotalDonations(); // Update the display
        console.log('Donation successful:', result);
        alert('Thank you for your donation!');
      }).catch(function(err) {
        console.log(err.message);
      });
    });
  },
  
  displayTotalDonations: function() {
    var donationInstance;

    App.contracts.Adoption.deployed().then(function(instance) {
        donationInstance = instance;

        return donationInstance.getTotalDonations.call();
    }).then(function(totalDonations) {
        var totalInEther = totalDonations * Math.pow(10, -18);
        $('#totalDonations').text(totalInEther.toString() + " ETH");
    }).catch(function(err) {
        console.log("Error in displayTotalDonations:", err.message);
    });
},

};

$(function() {
  $(window).load(function() {
    App.init().then(function() {
      // Initially set "Click to see"
      $('#mostAdoptedBreed').html('<a href="#">Click to see</a>');

      // Set up the click event for displaying the most adopted breed
      $('#mostAdoptedBreed a').on('click', function(event) {
        event.preventDefault();
        console.log("Click to see triggered");  // Log to check if click is working
        App.displayMostAdoptedBreed();  // Call function to display the breed
      });
    });
  });
});
