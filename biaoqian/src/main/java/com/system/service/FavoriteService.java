package com.system.service;

import com.system.entity.Favorite;
import com.system.mapper.FavoriteMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.stereotype.Service;

@Service
public class FavoriteService {
    
    @Autowired
    private FavoriteMapper favoriteMapper;
    
    public boolean addFavorite(Long userId, Long infoId) {
        Favorite exist = favoriteMapper.findByUserIdAndInfoId(userId, infoId);
        if (exist != null) {
            return false;
        }
        Favorite favorite = new Favorite();
        favorite.setUserId(userId);
        favorite.setInfoId(infoId);
        return favoriteMapper.insert(favorite) > 0;
    }
    
    public boolean removeFavorite(Long userId, Long infoId) {
        return favoriteMapper.delete(userId, infoId) > 0;
    }
}

