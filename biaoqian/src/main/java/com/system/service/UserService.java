package com.system.service;

import com.system.entity.User;
import com.system.mapper.UserMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class UserService {
    
    @Autowired
    private UserMapper userMapper;
    
    public User login(String username, String password) {
        User user = userMapper.findByUsername(username);
        if (user != null && user.getPassword().equals(password)) {
            return user;
        }
        return null;
    }
    
    public boolean register(User user) {
        User exist = userMapper.findByUsername(user.getUsername());
        if (exist != null) {
            return false;
        }
        return userMapper.insert(user) > 0;
    }
    
    public User findById(Long id) {
        return userMapper.findById(id);
    }
    
    public boolean update(User user) {
        return userMapper.update(user) > 0;
    }
}

