pragma solidity ^0.5.0;

contract Adoption {

	address[16] public adopters;
	// Adopting a pet
	function adopt(uint petId) public returns (uint) {
	  require(petId >= 0 && petId <= 15);

	  adopters[petId] = msg.sender;

	  return petId;
	}

	// Retrieving the adopters
	function getAdopters() public view returns (address[16] memory) {
	  return adopters;
	}

    // Donation
    address public owner;
    mapping(address => uint) public donations;
    uint256 public totalDonations;

    constructor() public {
        owner = msg.sender;
    }

    event DonationReceived(address indexed donor, uint amount);

    function donate() public payable {
        require(msg.value > 0, "Donation must be more than 0 ETH");
        donations[msg.sender] += msg.value;
        totalDonations += msg.value;
        emit DonationReceived(msg.sender, msg.value);
    }

    function getTotalDonations() public view returns (uint256) {
        return totalDonations;
    }

    function withdraw() public {
        require(msg.sender == owner, "Only owner can withdraw");

        (bool success, ) = owner.call.value(address(this).balance)("");
        require(success, "Transfer failed.");
    }

    function getBalance() public view returns (uint) {
        return address(this).balance;
    }

}